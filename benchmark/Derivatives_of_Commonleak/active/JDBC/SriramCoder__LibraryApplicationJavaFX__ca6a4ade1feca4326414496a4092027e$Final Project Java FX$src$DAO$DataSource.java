package DAO;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;

public class DataSource implements AutoCloseable {

	protected Connection connection;
	private String url = "jdbc:mysql://219.223.206.186:3307/testdb?user=testuser&password=TestPass123!";
    private String username = "testuser";
    private String password = "TestPass123!";

    public DataSource() {
    	try {
            connection = DriverManager.getConnection(url, username, password);
        } catch(SQLException e) {
            System.out.println("Error connecting to database: " + e);
            System.exit(-1);
        }
    }

	@Override
	public void close() {
    	try {
            connection.close();
            connection = null;
        } catch(SQLException e) {
            System.out.println("Error closing connection: " + e);
        }
	}
}
