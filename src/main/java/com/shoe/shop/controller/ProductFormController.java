package com.shoe.shop.controller;

import com.shoe.shop.model.Product;
import com.shoe.shop.service.ProductService;
import javafx.collections.FXCollections;
import javafx.fxml.FXML;
import javafx.scene.control.*;
import javafx.stage.Stage;

public class ProductFormController {

    @FXML
    private TextField articleField;
    @FXML
    private TextField nameField;
    @FXML
    private ComboBox<String> categoryCombo;
    @FXML
    private TextField priceField;
    @FXML
    private TextField discountField;
    @FXML
    private TextField quantityField;
    @FXML
    private TextField manufacturerField;
    @FXML
    private TextArea descriptionArea;
    @FXML
    private Label errorLabel;

    private final ProductService productService = new ProductService();
    private Product product;
    private boolean saved = false;

    @FXML
    public void initialize() {
        categoryCombo.setItems(FXCollections.observableArrayList(
                "Кроссовки", "Ботинки", "Сапоги", "Туфли", "Сандалии"
        ));
        categoryCombo.getSelectionModel().selectFirst();
    }

    public void setProduct(Product product) {
        this.product = product;

        articleField.setText(product.getArticle());
        nameField.setText(product.getName());
        categoryCombo.setValue(product.getCategory());
        priceField.setText(String.valueOf(product.getPrice()));
        discountField.setText(String.valueOf(product.getDiscount()));
        quantityField.setText(String.valueOf(product.getQuantity()));
        manufacturerField.setText(product.getManufacturer());
        descriptionArea.setText(product.getDescription());

        Stage stage = (Stage) articleField.getScene().getWindow();
        stage.setTitle("Редактирование товара");
    }

    @FXML
    private void handleSave() {
        if (!validate()) {
            return;
        }

        if (product == null) {
            product = new Product();
        }

        product.setArticle(articleField.getText().trim());
        product.setName(nameField.getText().trim());
        product.setCategory(categoryCombo.getValue());
        product.setPrice(Double.parseDouble(priceField.getText().trim()));

        String discountText = discountField.getText().trim();
        product.setDiscount(discountText.isEmpty() ? 0 : Integer.parseInt(discountText));

        product.setQuantity(Integer.parseInt(quantityField.getText().trim()));
        product.setManufacturer(manufacturerField.getText().trim());
        product.setDescription(descriptionArea.getText().trim());

        try {
            productService.saveProduct(product);
            saved = true;
            closeWindow();
        } catch (Exception e) {
            errorLabel.setText("Ошибка сохранения: " + e.getMessage());
        }
    }

    private boolean validate() {
        errorLabel.setText("");

        if (articleField.getText().trim().isEmpty()) {
            errorLabel.setText("Артикул обязателен");
            articleField.requestFocus();
            return false;
        }

        if (nameField.getText().trim().isEmpty()) {
            errorLabel.setText("Название обязательно");
            nameField.requestFocus();
            return false;
        }

        if (categoryCombo.getValue() == null || categoryCombo.getValue().isEmpty()) {
            errorLabel.setText("Категория обязательна");
            categoryCombo.requestFocus();
            return false;
        }

        try {
            double price = Double.parseDouble(priceField.getText().trim());
            if (price <= 0) {
                errorLabel.setText("Цена должна быть больше 0");
                priceField.requestFocus();
                return false;
            }
        } catch (NumberFormatException e) {
            errorLabel.setText("Неверный формат цены");
            priceField.requestFocus();
            return false;
        }

        String discountText = discountField.getText().trim();
        if (!discountText.isEmpty()) {
            try {
                int discount = Integer.parseInt(discountText);
                if (discount < 0 || discount > 100) {
                    errorLabel.setText("Скидка должна быть от 0 до 100");
                    discountField.requestFocus();
                    return false;
                }
            } catch (NumberFormatException e) {
                errorLabel.setText("Неверный формат скидки");
                discountField.requestFocus();
                return false;
            }
        }

        try {
            int quantity = Integer.parseInt(quantityField.getText().trim());
            if (quantity < 0) {
                errorLabel.setText("Количество не может быть отрицательным");
                quantityField.requestFocus();
                return false;
            }
        } catch (NumberFormatException e) {
            errorLabel.setText("Неверный формат количества");
            quantityField.requestFocus();
            return false;
        }

        return true;
    }

    @FXML
    private void handleCancel() {
        closeWindow();
    }

    private void closeWindow() {
        Stage stage = (Stage) articleField.getScene().getWindow();
        stage.close();
    }

    public boolean isSaved() {
        return saved;
    }
}
