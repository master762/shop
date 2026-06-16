package com.shoe.shop.model;

public class Session {

    private static Session instance;

    private User currentUser;
    private boolean isGuest;

    private Session() {
        this.isGuest = true;
    }

    public static Session getInstance() {
        if (instance == null) {
            instance = new Session();
        }
        return instance;
    }

    public void login(User user) {
        this.currentUser = user;
        this.isGuest = false;
        System.out.println("Вход: " + user.getLogin() + " (роль: " + user.getRole().getDisplayName() + ")");
    }

    public void loginAsGuest() {
        this.currentUser = null;
        this.isGuest = true;
        System.out.println("Вход как гость");
    }

    public void logout() {
        this.currentUser = null;
        this.isGuest = true;
    }

    public boolean isLoggedIn() {
        return currentUser != null && !isGuest;
    }

    public boolean isGuest() {
        return isGuest;
    }

    public User getCurrentUser() {
        return currentUser;
    }

    public Role getCurrentRole() {
        if (isGuest || currentUser == null) {
            return Role.GUEST;
        }
        return currentUser.getRole();
    }

    public boolean hasRole(Role role) {
        return getCurrentRole() == role;
    }

    public boolean isAdmin() {
        return hasRole(Role.ADMIN);
    }

    public boolean isManager() {
        return hasRole(Role.MANAGER);
    }

    public boolean isClient() {
        return hasRole(Role.CLIENT);
    }

    public boolean canEdit() {
        return isAdmin();
    }

    public boolean canDelete() {
        return isAdmin();
    }

    public boolean canViewOrders() {
        return isAdmin() || isManager();
    }

    public boolean canUseFilters() {
        return isAdmin() || isManager();
    }
}
