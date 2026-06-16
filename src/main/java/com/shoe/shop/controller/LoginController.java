package com.shoe.shop.controller;

import com.shoe.shop.model.Session;
import com.shoe.shop.model.User;
import com.shoe.shop.service.UserService;
import com.shoe.shop.util.SceneManager;
import javafx.fxml.FXML;
import javafx.scene.control.Label;
import javafx.scene.control.PasswordField;
import javafx.scene.control.TextField;

import java.io.IOException;

public class LoginController {

    @FXML
    private TextField loginField;

    @FXML
    private PasswordField passwordField;

    @FXML
    private Label messageLabel;

    private final UserService userService = new UserService();

    @FXML
    private void handleLogin() throws IOException {
        String login = loginField.getText();
        String password = passwordField.getText();

        if (login.isEmpty() || password.isEmpty()) {
            messageLabel.setText("Заполните все поля!");
            return;
        }

        User user = userService.authenticate(login, password);

        if (user != null) {
            Session.getInstance().login(user);
            SceneManager.switchScene("/fxml/products.fxml", "Товары");
        } else {
            messageLabel.setText("Неверный логин или пароль");
        }
    }

    @FXML
    private void handleGuestLogin() throws IOException {
        Session.getInstance().loginAsGuest();
        SceneManager.switchScene("/fxml/products.fxml", "Товары");
    }
}
