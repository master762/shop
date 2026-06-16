package com.shoe.shop.repository;

import com.shoe.shop.model.Order;
import com.shoe.shop.model.OrderItem;
import com.shoe.shop.util.DatabaseConnection;

import java.sql.Connection;
import java.sql.Date;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.sql.Types;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

public class OrderRepository {

    public List<Order> findAll() {
        List<Order> orders = new ArrayList<>();
        String sql = "SELECT o.id, o.order_date, o.status, o.total_amount, u.full_name AS customer_name " +
                "FROM orders o " +
                "LEFT JOIN users u ON o.user_id = u.id " +
                "ORDER BY o.order_date DESC";

        try {
            Connection conn = DatabaseConnection.getConnection();
            try (Statement stmt = conn.createStatement();
                 ResultSet rs = stmt.executeQuery(sql)) {
                while (rs.next()) {
                    Order order = mapResultSetToOrder(rs);
                    order.setItems(findItemsByOrderId(order.getId()));
                    orders.add(order);
                }
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return orders;
    }

    public Order findById(Long id) {
        String sql = "SELECT o.id, o.order_date, o.status, o.total_amount, u.full_name AS customer_name " +
                "FROM orders o " +
                "LEFT JOIN users u ON o.user_id = u.id " +
                "WHERE o.id = ?";

        try {
            Connection conn = DatabaseConnection.getConnection();
            try (PreparedStatement stmt = conn.prepareStatement(sql)) {
                stmt.setLong(1, id);
                try (ResultSet rs = stmt.executeQuery()) {
                    if (rs.next()) {
                        Order order = mapResultSetToOrder(rs);
                        order.setItems(findItemsByOrderId(order.getId()));
                        return order;
                    }
                }
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return null;
    }

    public List<OrderItem> findItemsByOrderId(Long orderId) {
        List<OrderItem> items = new ArrayList<>();
        String sql = "SELECT oi.id, oi.order_id, oi.product_id, oi.quantity, oi.price, p.name AS product_name " +
                "FROM order_items oi " +
                "JOIN products p ON oi.product_id = p.id " +
                "WHERE oi.order_id = ?";

        try {
            Connection conn = DatabaseConnection.getConnection();
            try (PreparedStatement stmt = conn.prepareStatement(sql)) {
                stmt.setLong(1, orderId);
                try (ResultSet rs = stmt.executeQuery()) {
                    while (rs.next()) {
                        items.add(mapResultSetToOrderItem(rs));
                    }
                }
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return items;
    }

    public void save(Order order) {
        String sql = "INSERT INTO orders (user_id, order_date, status, total_amount) VALUES (?, ?, ?, ?)";

        try {
            Connection conn = DatabaseConnection.getConnection();
            try (PreparedStatement stmt = conn.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
                Long userId = findUserIdByCustomer(order.getCustomer());
                if (userId == null) {
                    stmt.setNull(1, Types.INTEGER);
                } else {
                    stmt.setLong(1, userId);
                }
                stmt.setDate(2, Date.valueOf(order.getOrderDate()));
                stmt.setString(3, order.getStatus());
                stmt.setDouble(4, order.getTotalPrice());

                stmt.executeUpdate();

                try (ResultSet rs = stmt.getGeneratedKeys()) {
                    if (rs.next()) {
                        order.setId(rs.getLong(1));
                    }
                }
                saveOrderItems(order);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    private void saveOrderItems(Order order) {
        String sql = "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (?, ?, ?, ?)";

        try {
            Connection conn = DatabaseConnection.getConnection();
            try (PreparedStatement stmt = conn.prepareStatement(sql)) {
                for (OrderItem item : order.getItems()) {
                    stmt.setLong(1, order.getId());
                    stmt.setLong(2, item.getProductId());
                    stmt.setInt(3, item.getQuantity());
                    stmt.setDouble(4, item.getPrice());
                    stmt.addBatch();
                }
                stmt.executeBatch();
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public void update(Order order) {
        String sql = "UPDATE orders SET user_id = ?, order_date = ?, status = ?, total_amount = ? WHERE id = ?";

        try {
            Connection conn = DatabaseConnection.getConnection();
            try (PreparedStatement stmt = conn.prepareStatement(sql)) {
                Long userId = findUserIdByCustomer(order.getCustomer());
                if (userId == null) {
                    stmt.setNull(1, Types.INTEGER);
                } else {
                    stmt.setLong(1, userId);
                }
                stmt.setDate(2, Date.valueOf(order.getOrderDate()));
                stmt.setString(3, order.getStatus());
                stmt.setDouble(4, order.getTotalPrice());
                stmt.setLong(5, order.getId());

                stmt.executeUpdate();
                deleteItemsByOrderId(order.getId());
                saveOrderItems(order);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    private Long findUserIdByCustomer(String customer) throws SQLException {
        if (customer == null || customer.isBlank() || customer.equalsIgnoreCase("Гость")) {
            return null;
        }
        Connection conn = DatabaseConnection.getConnection();
        String sql = "SELECT id FROM users WHERE full_name = ?";
        try (PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, customer.trim());
            try (ResultSet rs = stmt.executeQuery()) {
                if (rs.next()) {
                    return rs.getLong("id");
                }
            }
        }
        return null;
    }

    private void deleteItemsByOrderId(Long orderId) throws SQLException {
        Connection conn = DatabaseConnection.getConnection();
        try (PreparedStatement stmt = conn.prepareStatement("DELETE FROM order_items WHERE order_id = ?")) {
            stmt.setLong(1, orderId);
            stmt.executeUpdate();
        }
    }

    public void delete(Long id) {
        try {
            Connection conn = DatabaseConnection.getConnection();
            try (PreparedStatement delItems = conn.prepareStatement("DELETE FROM order_items WHERE order_id = ?");
                 PreparedStatement delOrder = conn.prepareStatement("DELETE FROM orders WHERE id = ?")) {
                delItems.setLong(1, id);
                delItems.executeUpdate();
                delOrder.setLong(1, id);
                delOrder.executeUpdate();
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    private static LocalDate readOrderDate(ResultSet rs) throws SQLException {
        try {
            Date sqlDate = rs.getDate("order_date");
            if (sqlDate != null) {
                return sqlDate.toLocalDate();
            }
        } catch (SQLException ignored) {
        }
        String raw = rs.getString("order_date");
        if (raw == null || raw.isBlank()) {
            return null;
        }
        return LocalDate.parse(raw.trim().substring(0, 10));
    }

    private Order mapResultSetToOrder(ResultSet rs) throws SQLException {
        Order order = new Order();
        order.setId(rs.getLong("id"));
        order.setOrderDate(readOrderDate(rs));
        String name = rs.getString("customer_name");
        order.setCustomer(name != null && !name.isBlank() ? name : "Гость");
        order.setStatus(rs.getString("status"));
        order.setTotalPrice(rs.getDouble("total_amount"));
        return order;
    }

    private OrderItem mapResultSetToOrderItem(ResultSet rs) throws SQLException {
        OrderItem item = new OrderItem();
        item.setId(rs.getLong("id"));
        item.setOrderId(rs.getLong("order_id"));
        item.setProductId(rs.getLong("product_id"));
        item.setProductName(rs.getString("product_name"));
        item.setQuantity(rs.getInt("quantity"));
        item.setPrice(rs.getDouble("price"));
        return item;
    }
}
