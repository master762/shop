package com.shoe.shop.service;

import com.shoe.shop.model.Order;
import com.shoe.shop.repository.OrderRepository;

import java.util.List;

public class OrderService {

    private final OrderRepository orderRepository = new OrderRepository();

    public List<Order> getAllOrders() {
        return orderRepository.findAll();
    }

    public Order getOrderById(Long id) {
        return orderRepository.findById(id);
    }

    public void saveOrder(Order order) {
        orderRepository.save(order);
    }

    public void updateOrder(Order order) {
        orderRepository.update(order);
    }

    public void deleteOrder(Long id) {
        orderRepository.delete(id);
    }
}
