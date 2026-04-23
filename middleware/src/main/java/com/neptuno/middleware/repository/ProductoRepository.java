package com.neptuno.middleware.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.neptuno.middleware.model.Producto; // Añade este import

@Repository
public interface ProductoRepository extends JpaRepository<Producto, Integer> {
    // Añade esta línea mágica. Spring Boot hará el "SELECT" automáticamente.
    Optional<Producto> findByName(String name);
}