package com.shoe.shop.util;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.stream.Collectors;

public class DatabaseBootstrap {

    public static void init() {
        try {
            Connection conn = DatabaseConnection.getConnection();
            if (tableExists(conn, "users")) {
                return;
            }
            executeScript(conn, "/sql/schema.sql");
            executeScript(conn, "/sql/test_data.sql");
            System.out.println("База данных инициализирована");
        } catch (SQLException e) {
            System.err.println("Ошибка инициализации БД: " + e.getMessage());
            e.printStackTrace();
        }
    }

    private static boolean tableExists(Connection conn, String tableName) throws SQLException {
        try (Statement stmt = conn.createStatement();
             ResultSet rs = stmt.executeQuery(
                     "SELECT name FROM sqlite_master WHERE type='table' AND name='" + tableName + "'")) {
            return rs.next();
        }
    }

    private static void executeScript(Connection conn, String resourcePath) throws SQLException {
        try (InputStream is = DatabaseBootstrap.class.getResourceAsStream(resourcePath)) {
            if (is == null) {
                throw new SQLException("Не найден файл: " + resourcePath);
            }
            String sql = new BufferedReader(new InputStreamReader(is, StandardCharsets.UTF_8))
                    .lines()
                    .collect(Collectors.joining("\n"));

            for (String statement : sql.split(";")) {
                String trimmed = statement.trim();
                if (!trimmed.isEmpty()) {
                    try (Statement stmt = conn.createStatement()) {
                        stmt.execute(trimmed);
                    }
                }
            }
        } catch (SQLException e) {
            throw e;
        } catch (Exception e) {
            throw new SQLException("Ошибка чтения " + resourcePath, e);
        }
    }
}
