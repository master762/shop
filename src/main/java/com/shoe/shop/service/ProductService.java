package com.shoe.shop.service;

import com.shoe.shop.model.Product;
import com.shoe.shop.repository.ProductRepository;

import java.util.List;

public class ProductService {

    private final ProductRepository productRepository = new ProductRepository();

    public List<Product> getAllProducts() {
        return productRepository.findAll();
    }

    public Product getProductById(Long id) {
        return productRepository.findById(id);
    }

    public void saveProduct(Product product) {
        if (product.getId() == null) {
            productRepository.save(product);
        } else {
            productRepository.update(product);
        }
    }

    public void deleteProduct(Long id) {
        productRepository.delete(id);
    }
}
