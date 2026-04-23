package com.neptuno.middleware.model;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;

@Entity
@Table(name = "clientes") // Nombre de la tabla en tu base de datos neptuno
public class Cliente {

    @Id
    @Column(name = "IdCliente")
    private String id;

    @Column(name = "NombreCompañia")
    private String companyName;

    @Column(name = "NombreContacto")
    private String contactName;

    @Column(name = "Telefono")
    private String phone;

    // Constructor vacío obligatorio para JPA
    public Cliente() {}

    // --- GETTERS Y SETTERS ---
    public String getId() { return id; }
    public void setId(String id) { this.id = id; }

    public String getCompanyName() { return companyName; }
    public void setCompanyName(String companyName) { this.companyName = companyName; }

    public String getContactName() { return contactName; }
    public void setContactName(String contactName) { this.contactName = contactName; }

    public String getPhone() { return phone; }
    public void setPhone(String phone) { this.phone = phone; }
}