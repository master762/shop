package com.shoe.shop.controller;

import com.shoe.shop.model.Product;
import com.shoe.shop.model.Session;
import com.shoe.shop.service.ProductService;
import com.shoe.shop.util.SceneManager;
import javafx.collections.FXCollections;
import javafx.collections.ObservableList;
import javafx.collections.transformation.FilteredList;
import javafx.collections.transformation.SortedList;
import javafx.fxml.FXML;
import javafx.fxml.FXMLLoader;
import javafx.scene.Parent;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.layout.HBox;
import javafx.stage.Modality;
import javafx.stage.Stage;

import java.io.IOException;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

public class ProductsController {

    @FXML
    private Label welcomeLabel;
    @FXML
    private Label countLabel;
    @FXML
    private Label roleLabel;

    @FXML
    private TableView<Product> productsTable;
    @FXML
    private TableColumn<Product, String> articleColumn;
    @FXML
    private TableColumn<Product, String> nameColumn;
    @FXML
    private TableColumn<Product, String> categoryColumn;
    @FXML
    private TableColumn<Product, Double> priceColumn;
    @FXML
    private TableColumn<Product, Integer> discountColumn;
    @FXML
    private TableColumn<Product, Double> finalPriceColumn;
    @FXML
    private TableColumn<Product, Integer> quantityColumn;
    @FXML
    private TableColumn<Product, String> manufacturerColumn;

    @FXML
    private HBox filterPanel;
    @FXML
    private HBox adminPanel;
    @FXML
    private TextField searchField;
    @FXML
    private ComboBox<String> categoryCombo;

    @FXML
    private Button ordersButton;
    @FXML
    private Button editButton;
    @FXML
    private Button deleteButton;

    private ObservableList<Product> allProducts;
    private FilteredList<Product> filteredProducts;
    private SortedList<Product> sortedProducts;
    private final ProductService productService = new ProductService();
    private Product selectedProduct;

    @FXML
    public void initialize() {
        setupWelcome();
        setupPanelsByRole();
        setupTableColumns();
        loadProducts();

        productsTable.getSelectionModel().selectedItemProperty().addListener(
                (observable, oldValue, newValue) -> {
                    selectedProduct = newValue;
                    boolean hasSelection = (newValue != null);
                    if (editButton != null) {
                        editButton.setDisable(!hasSelection);
                    }
                    if (deleteButton != null) {
                        deleteButton.setDisable(!hasSelection);
                    }
                }
        );
    }

    private void setupWelcome() {
        Session session = Session.getInstance();

        if (session.isGuest()) {
            welcomeLabel.setText("Добро пожаловать, Гость!");
        } else {
            welcomeLabel.setText("Добро пожаловать, " + session.getCurrentUser().getFullName() + "!");
        }

        roleLabel.setText("Роль: " + session.getCurrentRole().getDisplayName());
    }

    private void setupPanelsByRole() {
        Session session = Session.getInstance();

        boolean showFilters = session.canUseFilters();
        filterPanel.setVisible(showFilters);
        filterPanel.setManaged(showFilters);

        boolean showAdmin = session.canEdit();
        adminPanel.setVisible(showAdmin);
        adminPanel.setManaged(showAdmin);

        boolean showOrders = session.canViewOrders();
        ordersButton.setVisible(showOrders);
        ordersButton.setManaged(showOrders);
    }

    private void setupTableColumns() {
        articleColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("article"));
        nameColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("name"));
        categoryColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("category"));
        priceColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("price"));
        discountColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("discount"));
        quantityColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("quantity"));
        manufacturerColumn.setCellValueFactory(new javafx.scene.control.cell.PropertyValueFactory<>("manufacturer"));

        finalPriceColumn.setCellValueFactory(cellData -> {
            Product product = cellData.getValue();
            return new javafx.beans.property.SimpleDoubleProperty(product.getPriceWithDiscount()).asObject();
        });

        priceColumn.setCellFactory(col -> new TableCell<Product, Double>() {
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

        finalPriceColumn.setCellFactory(col -> new TableCell<Product, Double>() {
            @Override
            protected void updateItem(Double price, boolean empty) {
                super.updateItem(price, empty);

                if (empty || price == null) {
                    setText(null);
                    setStyle("");
                } else {
                    setText(String.format("%.2f ₽", price));

                    Product product = (Product) getTableRow().getItem();

                    if (product != null && product.getDiscount() != null && product.getDiscount() > 15) {
                        setStyle("-fx-background-color: #2E8B57;");
                    } else {
                        setStyle("");
                    }
                }
            }
        });

        discountColumn.setCellFactory(col -> new TableCell<Product, Integer>() {
            @Override
            protected void updateItem(Integer discount, boolean empty) {
                super.updateItem(discount, empty);
                if (empty || discount == null || discount == 0) {
                    setText("-");
                } else {
                    setText(discount + "%");
                }
            }
        });
    }

    private void loadProducts() {
        allProducts = FXCollections.observableArrayList(productService.getAllProducts());
        filteredProducts = new FilteredList<>(allProducts, p -> true);
        sortedProducts = new SortedList<>(filteredProducts);
        sortedProducts.comparatorProperty().bind(productsTable.comparatorProperty());
        productsTable.setItems(sortedProducts);

        setupFilters();
        loadCategories();
        updateCountLabel();
    }

    private void setupFilters() {
        searchField.textProperty().addListener((observable, oldValue, newValue) -> applyFilters());
        categoryCombo.valueProperty().addListener((observable, oldValue, newValue) -> applyFilters());
    }

    private void applyFilters() {
        filteredProducts.setPredicate(product -> {
            String searchText = searchField.getText();
            if (searchText != null && !searchText.isEmpty()) {
                String lowerCaseFilter = searchText.toLowerCase();
                String productName = product.getName().toLowerCase();

                if (!productName.contains(lowerCaseFilter)) {
                    return false;
                }
            }

            String selectedCategory = categoryCombo.getValue();
            if (selectedCategory != null && !selectedCategory.equals("Все")) {
                if (!product.getCategory().equals(selectedCategory)) {
                    return false;
                }
            }

            return true;
        });

        updateCountLabel();
    }

    private void loadCategories() {
        List<String> categories = allProducts.stream()
                .map(Product::getCategory)
                .distinct()
                .sorted()
                .collect(Collectors.toList());

        categories.add(0, "Все");

        categoryCombo.setItems(FXCollections.observableArrayList(categories));
        categoryCombo.getSelectionModel().selectFirst();
    }

    private void updateCountLabel() {
        int total = allProducts.size();
        int shown = filteredProducts.size();
        countLabel.setText(String.format("Показано: %d из %d", shown, total));
    }

    @FXML
    private void handleLogout() throws IOException {
        Session.getInstance().logout();
        SceneManager.switchScene("/fxml/login.fxml", "Вход в систему");
    }

    @FXML
    private void handleResetFilters() {
        searchField.clear();
        categoryCombo.getSelectionModel().selectFirst();
    }

    @FXML
    private void handleAddProduct() {
        openProductForm(null);
    }

    @FXML
    private void handleEditProduct() {
        if (selectedProduct == null) {
            showError("Выберите товар для редактирования");
            return;
        }
        openProductForm(selectedProduct);
    }

    private void openProductForm(Product product) {
        try {
            FXMLLoader loader = new FXMLLoader(getClass().getResource("/fxml/product_form.fxml"));
            Parent root = loader.load();

            Stage stage = new Stage();
            stage.setTitle(product == null ? "Добавление товара" : "Редактирование товара");
            stage.initModality(Modality.APPLICATION_MODAL);
            stage.setScene(new Scene(root));

            ProductFormController controller = loader.getController();
            if (product != null) {
                controller.setProduct(product);
            }

            stage.showAndWait();

            if (controller.isSaved()) {
                loadProducts();
            }
        } catch (IOException e) {
            e.printStackTrace();
            showError("Ошибка открытия формы");
        }
    }

    @FXML
    private void handleDeleteProduct() {
        if (selectedProduct == null) {
            showError("Выберите товар для удаления");
            return;
        }

        Alert alert = new Alert(Alert.AlertType.CONFIRMATION);
        alert.setTitle("Подтверждение удаления");
        alert.setHeaderText("Удаление товара");
        alert.setContentText("Вы уверены что хотите удалить товар \"" +
                selectedProduct.getName() + "\"?");

        Optional<ButtonType> result = alert.showAndWait();

        if (result.isPresent() && result.get() == ButtonType.OK) {
            try {
                productService.deleteProduct(selectedProduct.getId());
                loadProducts();
                selectedProduct = null;
                showInfo("Товар успешно удален");
            } catch (Exception e) {
                e.printStackTrace();
                showError("Ошибка удаления: " + e.getMessage());
            }
        }
    }

    @FXML
    private void handleViewOrders() throws IOException {
        SceneManager.switchScene("/fxml/orders.fxml", "Заказы");
    }

    private void showError(String message) {
        Alert alert = new Alert(Alert.AlertType.ERROR);
        alert.setTitle("Ошибка");
        alert.setHeaderText(null);
        alert.setContentText(message);
        alert.showAndWait();
    }

    private void showInfo(String message) {
        Alert alert = new Alert(Alert.AlertType.INFORMATION);
        alert.setTitle("Информация");
        alert.setHeaderText(null);
        alert.setContentText(message);
        alert.showAndWait();
    }
}
