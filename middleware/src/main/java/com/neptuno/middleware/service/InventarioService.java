package com.neptuno.middleware.service;

import java.util.List; // IMPORTANTE AÑADIR ESTO

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.neptuno.middleware.model.Cliente;
import com.neptuno.middleware.model.Pedido;
import com.neptuno.middleware.model.Producto;
import com.neptuno.middleware.repository.ClienteRepository;
import com.neptuno.middleware.repository.PedidoRepository;
import com.neptuno.middleware.repository.ProductoRepository;

@Service
public class InventarioService {

    @Autowired
    private ProductoRepository productoRepository;

    @Autowired
    private PedidoRepository pedidoRepository;

    @Autowired
    private ClienteRepository clienteRepository;

    // --- NUEVO MÉTODO PARA LISTAR TODO EL INVENTARIO ---
    public List<Producto> obtenerTodosLosProductos() {
        return productoRepository.findAll();
    }

    public Producto crearProducto(Producto producto) throws Exception {
        // Buscamos si ya existe
        var existente = productoRepository.findByName(producto.getName());
        if (existente.isPresent()) {
            throw new Exception("Denegado: Ya existe un producto llamado '" + producto.getName() + "'.");
        }
        return productoRepository.save(producto);
    }

    @Transactional(rollbackFor = Exception.class)
    public Pedido registrarPedido(Pedido pedido) throws Exception {
        Producto producto = productoRepository.findById(pedido.getProductId())
                .orElseThrow(() -> new Exception("Error: El producto no existe."));

        if (producto.getStock() < pedido.getQuantity()) {
            throw new Exception("Error: Stock insuficiente. Stock actual: " + producto.getStock());
        }

        producto.setStock(producto.getStock() - pedido.getQuantity());
        productoRepository.save(producto);

        return pedidoRepository.save(pedido);
    }

    public Cliente buscarCliente(String id) {
        return clienteRepository.findById(id).orElse(null);
    }

    public Producto actualizarStock(Integer id, Integer nuevoStock) throws Exception {
        Producto producto = productoRepository.findById(id)
                .orElseThrow(() -> new Exception("Error: El producto con ID " + id + " no existe."));
        
        producto.setStock(nuevoStock);
        return productoRepository.save(producto);
    }
}