package com.neptuno.middleware.repository;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.neptuno.middleware.model.Cliente;

@Repository
public interface ClienteRepository extends JpaRepository<Cliente, String> { 
    
}