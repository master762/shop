package com.shoe.shop.model;

public enum Role {
    GUEST("Гость"),
    CLIENT("Клиент"),
    MANAGER("Менеджер"),
    ADMIN("Администратор");

    private final String displayName;

    Role(String displayName) {
        this.displayName = displayName;
    }

    public String getDisplayName() {
        return displayName;
    }

    public static Role fromString(String roleStr) {
        if (roleStr == null) {
            return GUEST;
        }

        switch (roleStr.toUpperCase()) {
            case "ADMIN":
            case "АДМИНИСТРАТОР":
                return ADMIN;
            case "MANAGER":
            case "МЕНЕДЖЕР":
                return MANAGER;
            case "CLIENT":
            case "КЛИЕНТ":
                return CLIENT;
            default:
                return GUEST;
        }
    }
}
