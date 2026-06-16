package com.shoe.shop.service;

import com.shoe.shop.model.User;
import com.shoe.shop.repository.UserRepository;

public class UserService {

    private final UserRepository userRepository = new UserRepository();

    public User authenticate(String login, String password) {
        User user = userRepository.findByLogin(login);

        if (user != null && user.getPassword().equals(password)) {
            return user;
        }

        return null;
    }

    public User findById(Long id) {
        return userRepository.findById(id);
    }

    public User findByLogin(String login) {
        return userRepository.findByLogin(login);
    }
}
