package com.shoe.shop.controller;

import com.shoe.shop.model.Order;
import com.shoe.shop.model.OrderItem;
import com.shoe.shop.model.Session;
import com.shoe.shop.service.OrderService;
import com.shoe.shop.util.SceneManager;
import javafx.collections.FXCollections;
import javafx.collections.ObservableList;
import javafx.fxml.FXML;
import javafx.scene.control.*;
import javafx.scene.layout.HBox;

import java.io.IOException;
import java.time.LocalDate;

public class OrdersController {

    @FXML
    private TableView<Order> ordersTable;
    @FXML
    private TableColumn<Order, Long> idColumn;
    @FXML
    private TableColumn<Order, LocalDate> dateColumn;
    @FXML
    private TableColumn<Order, String> customerColumn;
    @FXML
    private TableColumn<Order, String> statusColumn;
    @FXML
    private TableColumn<Order, Double> totalColumn;

    @FXML
    private TableView<OrderItem> itemsTable;
    @FXML
    private TableColumn<OrderItem, String> productNameColumn;
    @FXML
    private TableColumn<OrderItem, Integer> quantityColumn;
    @FXML
    private TableColumn<OrderItem, Double> priceColumn;
    @FXML
    private TableColumn<OrderItem, Double> subtotalColumn;

    @FXML
    private Label countLabel;
    @FXML
    private HBox adminPanel;
    @FXML
    private Button editButton;
    @FXML
    private Button deleteButton;

    private ObservableList<Order> allOrders;
    private final OrderService orderService = new OrderService();
    private Order selectedOrder;

    @FXML
    public void initialize() {
        setupPanelsByRole();
        setupTableColumns();
        loadOrders();
        setupSelection();
    }

    private void setupPanelsByRole() {
        Session session = Session.getInstance();
        boolean showAdmin = session.canEdit();
        adminPanel.setVisible(showAdmin);
        adminPanel.setManaged(showAdmin);
    }

    private void setupTableColumns() {
        idColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("id"));
        dateColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("orderDate"));
        customerColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("customer"));
        statusColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("status"));
        totalColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("totalPrice"));

        totalColumn.setCellFactory(col -> new TableCell<Order, Double>() {
            @Override
            protected void updateItem(Double price, boolean empty) {
                super.updateItem(price, empty);
                if (empty || price == null) {
                    setText(null);
                } else {
                    setText(String.format("%.2f ₽", price));
                }
            }
        });

        productNameColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("productName"));
        quantityColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("quantity"));
        priceColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("price"));
        subtotalColumn.setCellValueFactory(cellData -> {
            OrderItem item = cellData.getValue();
            return new javafx.beans.property.SimpleDoubleProperty(item.getSubtotal()).asObject();
        });

        priceColumn.setCellFactory(col -> new TableCell<OrderItem, Double>() {
            @Override
            protected void updateItem(Double price, boolean empty) {
                super.updateItem(price, empty);
                setText(empty || price == null ? null : String.format("%.2f ₽", price));
            }
        });

        subtotalColumn.setCellFactory(col -> new TableCell<OrderItem, Double>() {
            @Override
            protected void updateItem(Double price, boolean empty) {
                super.updateItem(price, empty);
                setText(empty || price == null ? null : String.format("%.2f ₽", price));
            }
        });
    }

    private void setupSelection() {
        ordersTable.getSelectionModel().selectedItemProperty().addListener(
                (observable, oldValue, newValue) -> {
                    selectedOrder = newValue;

                    if (newValue != null) {
                        itemsTable.setItems(FXCollections.observableArrayList(newValue.getItems()));
                    } else {
                        itemsTable.setItems(FXCollections.observableArrayList());
                    }

                    if (editButton != null) {
                        editButton.setDisable(newValue == null);
                    }
                    if (deleteButton != null) {
                        deleteButton.setDisable(newValue == null);
                    }
                }
        );
    }

    private void loadOrders() {
        allOrders = FXCollections.observableArrayList(orderService.getAllOrders());
        ordersTable.setItems(allOrders);
        countLabel.setText("Всего заказов: " + allOrders.size());
    }

    @FXML
    private void handleBackToProducts() throws IOException {
        SceneManager.switchScene("/fxml/products.fxml", "Товары");
    }

    @FXML
    private void handleAddOrder() throws IOException {
        OrderFormController.clearEditingOrderId();
        SceneManager.switchScene("/fxml/order-form.fxml", "Добавить заказ");
    }

    @FXML
    private void handleEditOrder() throws IOException {
        if (selectedOrder == null) {
            showError("Выберите заказ для редактирования");
            return;
        }
        OrderFormController.setEditingOrderId(selectedOrder.getId());
        SceneManager.switchScene("/fxml/order-form.fxml", "Редактировать заказ");
    }

    @FXML
    private void handleDeleteOrder() {
        if (selectedOrder == null) {
            showError("Выберите заказ для удаления");
            return;
        }

        Alert alert = new Alert(Alert.AlertType.CONFIRMATION);
        alert.setTitle("Подтверждение удаления");
        alert.setContentText("Удалить заказ №" + selectedOrder.getId() + "?");

        alert.showAndWait().ifPresent(response -> {
            if (response == ButtonType.OK) {
                orderService.deleteOrder(selectedOrder.getId());
                loadOrders();
                selectedOrder = null;
                itemsTable.setItems(FXCollections.observableArrayList());
                showInfo("Заказ удален");
            }
        });
    }

    private void showError(String message) {
        Alert alert = new Alert(Alert.AlertType.ERROR);
        alert.setContentText(message);
        alert.showAndWait();
    }

    private void showInfo(String message) {
        Alert alert = new Alert(Alert.AlertType.INFORMATION);
        alert.setContentText(message);
        alert.showAndWait();
    }
}
