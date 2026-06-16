package com.shoe.shop;

import com.shoe.shop.util.DatabaseBootstrap;
import com.shoe.shop.util.SceneManager;
import javafx.application.Application;
import javafx.scene.image.Image;
import javafx.stage.Stage;

public class Main extends Application {

    @Override
    public void start(Stage primaryStage) throws Exception {
        DatabaseBootstrap.init();

        SceneManager.setPrimaryStage(primaryStage);
        SceneManager.switchScene("/fxml/login.fxml", "Вход в систему");

        try {
            Image icon = new Image(getClass().getResourceAsStream("/images/icon.png"));
            primaryStage.getIcons().add(icon);
        } catch (Exception e) {
            System.err.println("Не удалось загрузить иконку");
        }

        primaryStage.show();
    }

    public static void main(String[] args) {
        launch(args);
    }
}
