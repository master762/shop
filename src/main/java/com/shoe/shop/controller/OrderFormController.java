package com.shoe.shop.controller;

import com.shoe.shop.model.Order;
import com.shoe.shop.model.OrderItem;
import com.shoe.shop.service.OrderService;
import com.shoe.shop.util.SceneManager;
import javafx.collections.FXCollections;
import javafx.fxml.FXML;
import javafx.scene.control.Alert;
import javafx.scene.control.ComboBox;
import javafx.scene.control.DatePicker;
import javafx.scene.control.Label;
import javafx.scene.control.TextField;

import java.io.IOException;
import java.time.LocalDate;
import java.util.List;

public class OrderFormController {

    private static Long editingOrderId;

    @FXML
    private Label titleLabel;
    @FXML
    private TextField customerField;
    @FXML
    private DatePicker datePicker;
    @FXML
    private ComboBox<String> statusComboBox;
    @FXML
    private TextField productIdField;
    @FXML
    private TextField quantityField;
    @FXML
    private TextField priceField;
    @FXML
    private Label totalLabel;

    private final OrderService orderService = new OrderService();

    public static void setEditingOrderId(Long id) {
        editingOrderId = id;
    }

    public static void clearEditingOrderId() {
        editingOrderId = null;
    }

    @FXML
    public void initialize() {
        statusComboBox.setItems(FXCollections.observableArrayList(
                "Новый", "В обработке", "Завершен", "Отменен"
        ));
        statusComboBox.setValue("Новый");
        datePicker.setValue(LocalDate.now());

        quantityField.textProperty().addListener((obs, oldValue, newValue) -> updateTotal());
        priceField.textProperty().addListener((obs, oldValue, newValue) -> updateTotal());

        if (editingOrderId != null) {
            loadOrderForEdit();
        } else {
            titleLabel.setText("Добавить заказ");
        }
    }

    private void loadOrderForEdit() {
        Order order = orderService.getOrderById(editingOrderId);
        if (order == null) {
            showError("Заказ не найден");
            return;
        }

        titleLabel.setText("Редактировать заказ №" + order.getId());
        if (order.getCustomer() != null && !order.getCustomer().equals("Гость")) {
            customerField.setText(order.getCustomer());
        }
        datePicker.setValue(order.getOrderDate());
        statusComboBox.setValue(order.getStatus());

        List<OrderItem> items = order.getItems();
        if (!items.isEmpty()) {
            OrderItem item = items.get(0);
            productIdField.setText(String.valueOf(item.getProductId()));
            quantityField.setText(String.valueOf(item.getQuantity()));
            priceField.setText(String.valueOf(item.getPrice()));
        }

        updateTotal();
    }

    @FXML
    private void handleSave() throws IOException {
        if (!validateForm()) {
            return;
        }

        Order order = buildOrderFromForm();
        if (editingOrderId == null) {
            orderService.saveOrder(order);
        } else {
            order.setId(editingOrderId);
            orderService.updateOrder(order);
        }

        clearEditingOrderId();
        SceneManager.switchScene("/fxml/orders.fxml", "Заказы");
    }

    private Order buildOrderFromForm() {
        Order order = new Order();
        order.setCustomer(parseCustomer());
        order.setOrderDate(datePicker.getValue());
        order.setStatus(statusComboBox.getValue());

        OrderItem item = new OrderItem();
        item.setProductId(Long.parseLong(productIdField.getText().trim()));
        item.setQuantity(Integer.parseInt(quantityField.getText().trim()));
        item.setPrice(Double.parseDouble(priceField.getText().trim()));

        order.setItems(List.of(item));
        order.setTotalPrice(item.getSubtotal());
        return order;
    }

    private String parseCustomer() {
        String value = customerField.getText().trim();
        if (value.isEmpty()) {
            return "Гость";
        }
        return value;
    }

    private boolean validateForm() {
        try {
            if (datePicker.getValue() == null) {
                showError("Выберите дату заказа");
                return false;
            }
            if (statusComboBox.getValue() == null) {
                showError("Выберите статус");
                return false;
            }
            Long.parseLong(productIdField.getText().trim());
            int quantity = Integer.parseInt(quantityField.getText().trim());
            double price = Double.parseDouble(priceField.getText().trim());
            if (quantity <= 0 || price <= 0) {
                showError("Количество и цена должны быть больше 0");
                return false;
            }
            return true;
        } catch (NumberFormatException e) {
            showError("Проверьте числа: ID товара, количество и цену");
            return false;
        }
    }

    private void updateTotal() {
        try {
            int quantity = Integer.parseInt(quantityField.getText().trim());
            double price = Double.parseDouble(priceField.getText().trim());
            totalLabel.setText(String.format("Итого: %.2f ₽", quantity * price));
        } catch (NumberFormatException e) {
            totalLabel.setText("Итого: 0.00 ₽");
        }
    }

    @FXML
    private void handleBack() throws IOException {
        clearEditingOrderId();
        SceneManager.switchScene("/fxml/orders.fxml", "Заказы");
    }

    private void showError(String message) {
        Alert alert = new Alert(Alert.AlertType.ERROR);
        alert.setContentText(message);
        alert.showAndWait();
    }
}
