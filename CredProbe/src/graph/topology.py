import logging
import threading

from langgraph.graph import END, StateGraph

from src.config.settings import settings
from src.graph.state import GraphState
from src.nodes.dispatcher import CredentialDispatcher, CredentialDone
from src.nodes.extractor import NodeExtractor
from src.nodes.fixer import NodeFixer
from src.nodes.generator import NodeGenerator
from src.nodes.learner import NodeLearner
from src.nodes.runner import NodeRunner

# Ensure the graph structure file is written only once in a multi-threaded environment
_graph_exported = False
_graph_export_lock = threading.Lock()


def create_workflow():
    logger = logging.getLogger("Workflow") 
    # 1. Instantiate nodes
    extractor = NodeExtractor()
    credential_dispatcher = CredentialDispatcher()
    generator = NodeGenerator()
    runner = NodeRunner()
    fixer = NodeFixer()
    credential_done = CredentialDone()
    # Use NodeLearner with a reference to the generator memory
    learner = NodeLearner(memory_manager=generator.memory)

    # 2. Build the graph
    workflow = StateGraph(GraphState)
    
    workflow.add_node("extractor", extractor.process)
    workflow.add_node("credential_dispatcher", credential_dispatcher.process)
    workflow.add_node("generator", generator.process)
    workflow.add_node("runner", runner.process)
    workflow.add_node("fixer", fixer.process)
    workflow.add_node("learner", learner.process)
    workflow.add_node("credential_done", credential_done.process)

    # 3. Edges and routing logic
    workflow.set_entry_point("extractor")
    
    # --- Route 1: Extractor decision ---
    def check_extractor(state: GraphState):
        """Check whether credentials were extracted; if so, proceed to dispatching."""
        key_info_list = state.get("key_info_list", [])
        
        if not key_info_list or len(key_info_list) == 0:
            logger.info("No credentials extracted. Ending workflow.")
            return "end"
        
        logger.info("Extracted %d credential(s), dispatching", len(key_info_list))
        return "continue"

    workflow.add_conditional_edges(
        "extractor",
        check_extractor,
        {
            "continue": "credential_dispatcher",
            "end": END
        }
    )
    
    # --- Route 2: credential_dispatcher -> generator ---
    workflow.add_edge("credential_dispatcher", "generator")
    
    # --- Route 3: Generator always proceeds to runner ---
    workflow.add_edge("generator", "runner")
    
    # Ablation-specific loggers aligned with node logger names
    _learner_logger = logging.getLogger("Learner")
    _fixer_logger = logging.getLogger("Fixer")

    # --- Route 4: runner decision (Self-Correction core) ---
    def check_runner(state: GraphState):
        flags = state.get("config_flags", {})
        enable_diagnosis = flags.get("enable_diagnosis", True)
        enable_memory = flags.get("enable_memory", True)

        # Get the most recent execution result
        runner_records = state.get("runner_records", []) or []
        if not runner_records:
            return "credential_done"

        last_runner_record = runner_records[-1]
        
        # Case A: execution succeeded -> decide whether to enter Learner based on enable_memory
        if last_runner_record["code_run_success"]:
            if enable_memory:
                logger.info("Execution verified successfully. Proceeding to Learner.")
                return "learner"
            else:
                _learner_logger.info("[Ablation] Learner DISABLED (enable_memory=False)")
                return "credential_done"
        
        # Case B: max retries reached -> record failure and move to next credential
        if state.get("retry_count", 0) >= settings.MAX_FIX_RETRIES:
            logger.info("Max retries (%d) reached. Moving to next credential.", settings.MAX_FIX_RETRIES)
            return "credential_done"

        # Case C: execution failed -> decide whether to enter Fixer based on enable_diagnosis
        if enable_diagnosis:
            return "fixer"
        else:
            _fixer_logger.info("[Ablation] Fixer DISABLED (enable_diagnosis=False)")
            return "credential_done"

    workflow.add_conditional_edges(
        "runner",
        check_runner,
        {
            "learner": "learner",
            "fixer": "fixer",
            "credential_done": "credential_done",
        }
    )
    
    # --- Route 5: repair loop ---
    workflow.add_edge("fixer", "runner") 
    
    # --- Route 6: Learner -> credential_done ---
    workflow.add_edge("learner", "credential_done")
    
    # --- Route 7: credential_done decision: are there more credentials? ---
    def check_all_credentials_done(state: GraphState):
        """Check whether all credentials have been processed."""
        index = state.get("current_credential_index", 0)
        key_info_list = state.get("key_info_list", [])
        
        if index < len(key_info_list):
            logger.info("Moving to credential [%d/%d]", index + 1, len(key_info_list))
            return "next"
        
        logger.info("All %d credential(s) processed, ending workflow", len(key_info_list))
        return "end"

    workflow.add_conditional_edges(
        "credential_done",
        check_all_credentials_done,
        {
            "next": "credential_dispatcher",
            "end": END,
        }
    )
    
    app = workflow.compile()
    
    # Graph structure export: thread-safe, written only once
    # global _graph_exported
    # if not _graph_exported:
    #     with _graph_export_lock:
    #         if not _graph_exported:
    #             try:
    #                 graph_png_path = os.path.join(settings.BASE_PATH, "graph_structure.png")
    #                 graph_md_path = os.path.join(settings.BASE_PATH, "graph_structure.md")
                    
    #                 graph_png = app.get_graph().draw_mermaid_png()
    #                 with open(graph_png_path, "wb") as f:
    #                     f.write(graph_png)
    #                 logger.info("The workflow structure diagram has been saved to: %s", graph_png_path)
                    
    #                 mermaid_code = app.get_graph().draw_mermaid()
    #                 with open(graph_md_path, "w", encoding="utf-8") as f:
    #                     f.write(mermaid_code)
    #                 logger.info("The workflow structure diagram has been saved to: %s", graph_md_path)
    #             except Exception as e:
    #                 logger.warning("Failed to export graph structure: %s", e)
    #             finally:
    #                 _graph_exported = True
    
    # Return app and runner reference (used by Engine for container cleanup)
    return app, runner
