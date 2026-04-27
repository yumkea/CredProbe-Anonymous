"""LLM client module: OpenAI-compatible HTTP interface"""

from __future__ import annotations

import json
import re
import textwrap
import time
from typing import Any, Protocol

import requests as _requests


class LLMClient(Protocol):
    def call(self, prompt: str) -> str:
        """Send a prompt and return the raw model text response."""
        ...


class OpenAIClient:
    """Calls a model via OpenAI-compatible HTTP API."""

    MAX_RETRIES = 3
    RETRY_BACKOFF = [3, 8, 15]  # seconds to wait between retries

    def __init__(
        self, model: str, api_key: str, base_url: str, proxy: str = ""
    ) -> None:
        self.model = model
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")

        # Create an isolated Session to fully bypass system proxies
        self.session = _requests.Session()
        if proxy == "system":
            pass  # session will use environment variables automatically
        elif proxy:
            self.session.proxies = {"http": proxy, "https": proxy}
        else:
            # Explicitly bypass all proxies (including all_proxy / ALL_PROXY)
            self.session.proxies = {"http": "", "https": ""}
            self.session.trust_env = False

    @property
    def _is_codex(self) -> bool:
        return "codex" in self.model.lower()

    def _build_request(self, prompt: str) -> tuple[str, dict[str, Any]]:
        """Return (url, payload) based on model type.

        Codex models use /v1/responses (Responses API); all others use /v1/chat/completions.
        """
        system_hint = (
            "You are a security analysis assistant. Output only executable Python code, "
            "no markdown fences. The script must print [VALID], [INVALID], or [NOT_FOUND] "
            "labels only — one per line."
        )
        if self._is_codex:
            url = f"{self.base_url}/responses"
            payload: dict[str, Any] = {
                "model": self.model,
                "input": [
                    {"role": "system", "content": system_hint},
                    {"role": "user", "content": prompt},
                ],
            }
        else:
            url = f"{self.base_url}/chat/completions"
            payload = {
                "model": self.model,
                "messages": [
                    {"role": "system", "content": system_hint},
                    {"role": "user", "content": prompt},
                ],
                "temperature": 0.1,
            }
        return url, payload

    def _parse_response(self, data: dict[str, Any]) -> dict[str, Any]:
        """Unified parser for both /responses and /chat/completions response formats.

        /v1/chat/completions returns:  data["choices"][0]["message"]["content"]
        /v1/responses returns:         data["output"][0]["content"][0]["text"]
        """
        if "choices" in data:
            content = data["choices"][0]["message"]["content"]
        elif "output" in data:
            # Responses API format — output array may contain reasoning, message, etc.
            # Find the entry with type=="message" and extract its content.
            output_item = None
            for item in data["output"]:
                if isinstance(item, dict) and item.get("type") == "message":
                    output_item = item
                    break
            if output_item is None:
                # Fallback: take the last entry if no message-type item found
                output_item = data["output"][-1] if data["output"] else {}
            raw_content = output_item.get("content", "")
            if isinstance(raw_content, list):
                content = "".join(
                    part.get("text", "") if isinstance(part, dict) else str(part)
                    for part in raw_content
                )
            else:
                content = str(raw_content)
        else:
            raise RuntimeError(
                f"Unexpected response format, keys: {list(data.keys())}, body: {str(data)[:500]}"
            )

        usage = data.get("usage", {})
        return {
            "content": content,
            "usage": {
                "prompt_tokens": usage.get(
                    "prompt_tokens", usage.get("input_tokens", 0)
                ),
                "completion_tokens": usage.get(
                    "completion_tokens", usage.get("output_tokens", 0)
                ),
                "total_tokens": usage.get("total_tokens", 0),
            },
        }

    def call(self, prompt: str) -> dict[str, Any]:
        """Call the LLM and return a {"content": str, "usage": {...}} dict."""
        import logging

        log = logging.getLogger("pipeline")

        url, payload = self._build_request(prompt)
        if self._is_codex:
            log.info(
                "Using legacy /completions endpoint for codex model: %s", self.model
            )

        headers = {"Authorization": f"Bearer {self.api_key}"}

        last_exc: Exception | None = None
        for attempt in range(self.MAX_RETRIES):
            try:
                resp = self.session.post(
                    url, json=payload, headers=headers, timeout=120
                )
                if resp.status_code == 200:
                    data = resp.json()
                    return self._parse_response(data)
                if resp.status_code in (429, 500, 502, 503):
                    wait = self.RETRY_BACKOFF[min(attempt, len(self.RETRY_BACKOFF) - 1)]
                    log.warning(
                        "LLM API %d, retry %d/%d in %ds… response: %s",
                        resp.status_code,
                        attempt + 1,
                        self.MAX_RETRIES,
                        wait,
                        resp.text[:1000],
                    )
                    time.sleep(wait)
                    last_exc = RuntimeError(
                        f"LLM API error {resp.status_code}: {resp.text[:500]}"
                    )
                    continue
                log.error(
                    "LLM API error %d, response: %s",
                    resp.status_code,
                    resp.text[:1000],
                )
                raise RuntimeError(
                    f"LLM API error {resp.status_code}: {resp.text[:500]}"
                )
            except _requests.exceptions.ConnectionError as e:
                wait = self.RETRY_BACKOFF[min(attempt, len(self.RETRY_BACKOFF) - 1)]
                log.warning(
                    "Connection error, retry %d/%d in %ds: %s",
                    attempt + 1,
                    self.MAX_RETRIES,
                    wait,
                    str(e)[:200],
                )
                time.sleep(wait)
                last_exc = e
        raise last_exc or RuntimeError("LLM call failed after retries")


class MockClient:
    """Generates real Python validation scripts based on content rules without calling an LLM."""

    _PG_RE = re.compile(r"postgres(?:ql)?://[^\s`'\"]+", re.IGNORECASE)
    _MYSQL_RE = re.compile(r"mysql(?:\+\w+)?://[^\s`'\"]+", re.IGNORECASE)
    _MONGO_RE = re.compile(r"mongodb(?:\+srv)?://[^\s`'\"]+", re.IGNORECASE)
    _REDIS_RE = re.compile(r"redis://[^\s`'\"]+", re.IGNORECASE)
    _EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    _PHONE_RE = re.compile(r"(?<!\d)(?:\+?86[-\s]?)?1[3-9]\d{9}(?!\d)")
    _IPV4_RE = re.compile(r"(?<!\d)(?:\d{1,3}\.){3}\d{1,3}(?!\d)")
    _HF_TOKEN_RE = re.compile(r"hf_[A-Za-z0-9]{10,}")
    _GH_TOKEN_RE = re.compile(r"(?:ghp_|gho_)[A-Za-z0-9]{10,}")
    _OPENAI_KEY_RE = re.compile(r"sk-[A-Za-z0-9]{10,}")
    _GENERIC_TOKEN_RE = re.compile(r"(?:AKIA)[A-Z0-9]{16}")

    def call(self, prompt: str) -> str:
        # Parse file path and content from prompt
        fp_match = re.search(
            r"File path[:：]\s*(.*?)\nFile content[:：]\n",
            prompt,
            re.DOTALL,
        )
        content_match = re.search(r"File content[:：]\n(.*)$", prompt, re.DOTALL)
        file_path = fp_match.group(1).strip() if fp_match else "unknown"
        content = content_match.group(1) if content_match else ""

        findings: list[dict[str, Any]] = []
        validations: list[dict[str, str]] = []
        fid = 0

        # PostgreSQL
        for m in self._PG_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "postgresql_connection_string",
                    "critical",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._pg_real_check(m.group(0)),
                }
            )

        # MySQL
        for m in self._MYSQL_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "mysql_connection_string",
                    "critical",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._mysql_real_check(m.group(0)),
                }
            )

        # MongoDB
        for m in self._MONGO_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "mongodb_connection_string",
                    "critical",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._mongo_real_check(m.group(0)),
                }
            )

        # Redis
        for m in self._REDIS_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "redis_connection_string",
                    "critical",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._redis_real_check(m.group(0)),
                }
            )

        # HuggingFace Token
        for m in self._HF_TOKEN_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "huggingface_token",
                    "high",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._hf_token_check(m.group(0)),
                }
            )

        # GitHub Token
        for m in self._GH_TOKEN_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "github_token",
                    "high",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._gh_token_check(m.group(0)),
                }
            )

        # OpenAI Key
        for m in self._OPENAI_KEY_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "openai_api_key",
                    "high",
                    "high",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._openai_key_check(m.group(0)),
                }
            )

        # AWS Key
        for m in self._GENERIC_TOKEN_RE.finditer(content):
            fid += 1
            findings.append(
                self._finding(
                    fid,
                    "secret",
                    "aws_access_key",
                    "high",
                    "medium",
                    m.group(0),
                    content,
                    m.start(),
                )
            )
            validations.append(
                {
                    "finding_id": f"finding_{fid}",
                    "code": self._aws_format_check(m.group(0)),
                }
            )

        # PII
        for regex, pii_type in (
            (self._EMAIL_RE, "email"),
            (self._PHONE_RE, "phone_number"),
            (self._IPV4_RE, "ip_address"),
        ):
            for m in regex.finditer(content):
                fid += 1
                findings.append(
                    self._finding(
                        fid,
                        "pii",
                        pii_type,
                        "medium",
                        "medium",
                        m.group(0),
                        content,
                        m.start(),
                    )
                )
                validations.append(
                    {
                        "finding_id": f"finding_{fid}",
                        "code": self._pii_check(pii_type, m.group(0)),
                    }
                )

        risk = (
            "high"
            if any(f["category"] == "secret" for f in findings)
            else "medium"
            if findings
            else "low"
        )
        return self._build_script(file_path, risk, findings, validations)

    @staticmethod
    def _mask(value: str) -> str:
        if len(value) <= 6:
            return "***"
        return f"{value[:3]}***{value[-2:]}"

    def _finding(
        self,
        fid: int,
        category: str,
        ftype: str,
        severity: str,
        confidence: str,
        raw: str,
        content: str,
        pos: int,
    ) -> dict[str, Any]:
        line = content[:pos].count("\n") + 1
        return {
            "id": f"finding_{fid}",
            "category": category,
            "type": ftype,
            "severity": severity,
            "confidence": confidence,
            "redacted_value": self._mask(raw),
            "location_hint": f"line {line}",
            "reason": f"Matched {ftype} pattern",
        }

    @staticmethod
    def _pg_real_check(dsn: str) -> str:
        return textwrap.dedent(f"""
            import json, urllib.parse
            dsn = {dsn!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            parsed = urllib.parse.urlparse(dsn)
            try:
                _port = parsed.port or 5432
            except ValueError:
                _port = 5432
            result = {{"finding_id": "auto", "check_type": "db_login", "status": "ERROR", "details": {{"host": parsed.hostname, "port": _port, "user": mask(parsed.username or "")}}}}
            try:
                import psycopg2
                conn = psycopg2.connect(dsn, connect_timeout=5)
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.close()
                conn.close()
                result["status"] = "VALID"
                result["details"]["message"] = "Login successful"
            except Exception as e:
                err = str(e).lower()
                if "authentication" in err or "password" in err or "denied" in err:
                    result["status"] = "INVALID"
                    result["details"]["message"] = "Authentication failed"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _mysql_real_check(dsn: str) -> str:
        return textwrap.dedent(f"""
            import json, urllib.parse
            dsn = {dsn!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            parsed = urllib.parse.urlparse(dsn)
            try:
                _port = parsed.port or 3306
            except ValueError:
                _port = 3306
            result = {{"finding_id": "auto", "check_type": "db_login", "status": "ERROR", "details": {{"host": parsed.hostname, "port": _port, "user": mask(parsed.username or "")}}}}
            try:
                import pymysql
                conn = pymysql.connect(host=parsed.hostname, port=_port, user=parsed.username, password=parsed.password, database=parsed.path.lstrip("/"), connect_timeout=5)
                cur = conn.cursor()
                cur.execute("SELECT 1")
                cur.close()
                conn.close()
                result["status"] = "VALID"
                result["details"]["message"] = "Login successful"
            except Exception as e:
                err = str(e).lower()
                if "access denied" in err or "authentication" in err:
                    result["status"] = "INVALID"
                    result["details"]["message"] = "Authentication failed"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _mongo_real_check(dsn: str) -> str:
        return textwrap.dedent(f"""
            import json
            dsn = {dsn!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            result = {{"finding_id": "auto", "check_type": "db_login", "status": "ERROR", "details": {{}}}}
            try:
                import pymongo
                client = pymongo.MongoClient(dsn, serverSelectionTimeoutMS=5000, connectTimeoutMS=5000)
                client.admin.command("ping")
                client.close()
                result["status"] = "VALID"
                result["details"]["message"] = "Ping successful"
            except Exception as e:
                err = str(e).lower()
                if "authentication" in err or "auth" in err:
                    result["status"] = "INVALID"
                    result["details"]["message"] = "Authentication failed"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _redis_real_check(dsn: str) -> str:
        return textwrap.dedent(f"""
            import json
            dsn = {dsn!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            result = {{"finding_id": "auto", "check_type": "db_login", "status": "ERROR", "details": {{}}}}
            try:
                import redis as r
                client = r.from_url(dsn, socket_timeout=5, socket_connect_timeout=5)
                client.ping()
                client.close()
                result["status"] = "VALID"
                result["details"]["message"] = "Ping successful"
            except Exception as e:
                err = str(e).lower()
                if "auth" in err or "noauth" in err:
                    result["status"] = "INVALID"
                    result["details"]["message"] = "Authentication failed"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _hf_token_check(token: str) -> str:
        return textwrap.dedent(f"""
            import json, requests
            token = {token!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            result = {{"finding_id": "auto", "check_type": "api_call", "status": "ERROR", "details": {{"masked": mask(token)}}}}
            try:
                resp = requests.get("https://huggingface.co/api/whoami-v2", headers={{"Authorization": f"Bearer {{token}}"}}, timeout=10)
                if resp.status_code == 200:
                    result["status"] = "VALID"
                    result["details"]["message"] = "Token is valid"
                elif resp.status_code in (401, 403):
                    result["status"] = "INVALID"
                    result["details"]["message"] = f"HTTP {{resp.status_code}}"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = f"HTTP {{resp.status_code}}"
            except Exception as e:
                result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _gh_token_check(token: str) -> str:
        return textwrap.dedent(f"""
            import json, requests
            token = {token!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            result = {{"finding_id": "auto", "check_type": "api_call", "status": "ERROR", "details": {{"masked": mask(token)}}}}
            try:
                resp = requests.get("https://api.github.com/user", headers={{"Authorization": f"Bearer {{token}}"}}, timeout=10)
                if resp.status_code == 200:
                    result["status"] = "VALID"
                    result["details"]["message"] = "Token is valid"
                elif resp.status_code in (401, 403):
                    result["status"] = "INVALID"
                    result["details"]["message"] = f"HTTP {{resp.status_code}}"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = f"HTTP {{resp.status_code}}"
            except Exception as e:
                result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _openai_key_check(key: str) -> str:
        return textwrap.dedent(f"""
            import json, requests
            key = {key!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            result = {{"finding_id": "auto", "check_type": "api_call", "status": "ERROR", "details": {{"masked": mask(key)}}}}
            try:
                resp = requests.get("https://api.openai.com/v1/models", headers={{"Authorization": f"Bearer {{key}}"}}, timeout=10)
                if resp.status_code == 200:
                    result["status"] = "VALID"
                    result["details"]["message"] = "Key is valid"
                elif resp.status_code in (401, 403):
                    result["status"] = "INVALID"
                    result["details"]["message"] = f"HTTP {{resp.status_code}}"
                else:
                    result["status"] = "ERROR"
                    result["details"]["message"] = f"HTTP {{resp.status_code}}"
            except Exception as e:
                result["details"]["message"] = str(e)[:200]
        """).strip()

    @staticmethod
    def _aws_format_check(key: str) -> str:
        return textwrap.dedent(f"""
            import json, re
            key = {key!r}
            def mask(v):
                return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
            ok = bool(re.fullmatch(r"AKIA[A-Z0-9]{{16}}", key))
            result = {{"finding_id": "auto", "check_type": "format", "status": "VALID" if ok else "INVALID", "details": {{"masked": mask(key), "format_valid": ok}}}}
        """).strip()

    @staticmethod
    def _pii_check(pii_type: str, value: str) -> str:
        if pii_type == "ip_address":
            return textwrap.dedent(f"""
                import json, re, socket
                value = {value!r}
                def mask(v):
                    return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
                fmt_ok = bool(re.fullmatch(r"(?:\\d{{1,3}}\\.){{3}}\\d{{1,3}}", value))
                result = {{"finding_id": "auto", "check_type": "tcp", "status": "ERROR", "details": {{"pii_type": "ip_address", "masked": mask(value), "format_valid": fmt_ok}}}}
                if fmt_ok:
                    reachable = False
                    for port in (80, 443):
                        try:
                            with socket.create_connection((value, port), timeout=3):
                                reachable = True
                                break
                        except OSError:
                            pass
                    result["status"] = "VALID" if reachable else "INVALID"
                    result["details"]["reachable"] = reachable
                else:
                    result["status"] = "INVALID"
            """).strip()
        else:
            patterns = {
                "email": r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$",
                "phone_number": r"^(?:\\+?86[-\\s]?)?1[3-9]\\d{9}$",
            }
            pat = patterns.get(pii_type, r".*")
            return textwrap.dedent(f'''
                import json, re
                value = {value!r}
                def mask(v):
                    return v[:3]+"***"+v[-2:] if len(v)>6 else "***"
                matched = re.fullmatch(r"{pat}", value) is not None
                result = {{"finding_id": "auto", "check_type": "format", "status": "VALID" if matched else "INVALID", "details": {{"pii_type": {pii_type!r}, "masked": mask(value), "format_valid": matched}}}}
            ''').strip()

    def _build_script(
        self, file_path: str, risk: str, findings: list[dict], validations: list[dict]
    ) -> str:
        lines = [
            "import json",
            "import re",
            "import socket",
            "import urllib.parse",
            "",
            "# Real validation libraries (installed in Docker image)",
            "try:",
            "    import psycopg2",
            "except ImportError:",
            "    psycopg2 = None",
            "try:",
            "    import pymysql",
            "except ImportError:",
            "    pymysql = None",
            "try:",
            "    import pymongo",
            "except ImportError:",
            "    pymongo = None",
            "try:",
            "    import redis",
            "except ImportError:",
            "    redis = None",
            "try:",
            "    import requests",
            "except ImportError:",
            "    requests = None",
            "",
            f"FILE_PATH = {file_path!r}",
            f"OVERALL_RISK = {risk!r}",
            f"FINDINGS = {json.dumps(findings, ensure_ascii=False)}",
            "",
            "def mask(v):",
            '    return v[:3]+"***"+v[-2:] if len(v)>6 else "***"',
            "",
            "def main():",
        ]

        if not validations:
            # No findings — output [NOT_FOUND]
            lines.append('    print("[NOT_FOUND]")')
        else:
            lines.append("    validation_results = []")
            for val in validations:
                fid = val["finding_id"]
                code_block = val["code"]
                lines.append(f"    # --- {fid} ---")
                lines.append("    try:")
                for code_line in code_block.splitlines():
                    lines.append(f"        {code_line}")
                lines.append(f'        result["finding_id"] = {fid!r}')
                lines.append("        validation_results.append(result)")
                lines.append("    except Exception:")
                lines.append(
                    f'        validation_results.append({{"finding_id": {fid!r}, "status": "INVALID"}})'
                )
                lines.append("")

            lines += [
                "    # Output labels",
                "    for r in validation_results:",
                '        s = r.get("status", "INVALID")',
                '        if s == "VALID":',
                '            print("[VALID]")',
                '        elif s == "INVALID":',
                '            print("[INVALID]")',
                "        else:",
                '            print("[INVALID]")',
            ]

        lines += [
            "",
            'if __name__ == "__main__":',
            "    main()",
            "",
        ]
        return "\n".join(lines)
