package com.neptuno.middleware.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.neptuno.middleware.model.Cliente;
import com.neptuno.middleware.model.Pedido;
import com.neptuno.middleware.model.Producto;
import com.neptuno.middleware.service.InventarioService;

@RestController
@RequestMapping("/api")
public class InventarioController {


    @PutMapping("/productos/{id}/stock")
    public ResponseEntity<?> actualizarStockManual(@PathVariable Integer id, @RequestParam Integer nuevoStock) {
        try {
            Producto actualizado = inventarioService.actualizarStock(id, nuevoStock);
            return ResponseEntity.ok(actualizado);
        } catch (Exception e) {
            return new ResponseEntity<>(e.getMessage(), HttpStatus.BAD_REQUEST);
        }
    }

    

    @Autowired
    private InventarioService inventarioService;

    @GetMapping("/productos")
    public ResponseEntity<?> listarTodosLosProductos() {
        // Ahora usamos el inventarioService correctamente
        return ResponseEntity.ok(inventarioService.obtenerTodosLosProductos());
    }
    // El que crea productos
    @PostMapping("/productos")
    public ResponseEntity<?> crearProducto(@RequestBody Producto producto) {
        try {
            Producto nuevoProducto = inventarioService.crearProducto(producto);
            return new ResponseEntity<>(nuevoProducto, HttpStatus.CREATED);
        } catch (Exception e) {
            return new ResponseEntity<>(e.getMessage(), HttpStatus.INTERNAL_SERVER_ERROR);
        }
    }

    @PostMapping("/pedidos")
    public ResponseEntity<?> registrarPedido(@RequestBody Pedido pedido) {
        try {
            Pedido nuevoPedido = inventarioService.registrarPedido(pedido);
            return new ResponseEntity<>(nuevoPedido, HttpStatus.CREATED);
        } catch (Exception e) {
            return new ResponseEntity<>(e.getMessage(), HttpStatus.BAD_REQUEST);
        }
    }

    @GetMapping("/clientes/{id}")
public ResponseEntity<?> obtenerCliente(@PathVariable String id) {
    Cliente cliente = inventarioService.buscarCliente(id);
    if (cliente != null) {
        return ResponseEntity.ok(cliente);
    } else {
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body("Cliente no encontrado");
    }
}


}