CREATE TABLE IF NOT EXISTS productos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(255) UNIQUE NOT NULL,
    categoria VARCHAR(60) NOT NULL DEFAULT 'Otro',
    medida VARCHAR(60) NOT NULL DEFAULT '',
    diseno VARCHAR(120) NOT NULL DEFAULT '',
    existencias INTEGER NOT NULL DEFAULT 0,
    stock_minimo INTEGER NOT NULL DEFAULT 2,
    costo NUMERIC(12,2) NOT NULL DEFAULT 0,
    precio_venta NUMERIC(12,2) NOT NULL DEFAULT 0,
    precio_mayoreo NUMERIC(12,2) NOT NULL DEFAULT 0,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pedidos (
    id SERIAL PRIMARY KEY,
    cliente VARCHAR(255) NOT NULL,
    telefono VARCHAR(40) NOT NULL DEFAULT '',
    fecha_pedido DATE NOT NULL DEFAULT CURRENT_DATE,
    fecha_entrega DATE,
    estado VARCHAR(30) NOT NULL DEFAULT 'Pendiente',
    total NUMERIC(12,2) NOT NULL DEFAULT 0,
    notas TEXT NOT NULL DEFAULT '',
    inventario_descontado BOOLEAN NOT NULL DEFAULT FALSE,
    responsable_taller VARCHAR(120) NOT NULL DEFAULT '',
    fecha_compromiso_taller DATE,
    creado TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS pedido_detalle (
    id SERIAL PRIMARY KEY,
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
    producto_id INTEGER REFERENCES productos(id) ON DELETE SET NULL,
    descripcion VARCHAR(255) NOT NULL,
    cantidad INTEGER NOT NULL DEFAULT 1,
    precio_unitario NUMERIC(12,2) NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS caja (
    id SERIAL PRIMARY KEY,
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,
    tipo VARCHAR(10) NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    concepto VARCHAR(255) NOT NULL DEFAULT '',
    monto NUMERIC(12,2) NOT NULL,
    metodo VARCHAR(30) NOT NULL DEFAULT 'Efectivo',
    pedido_id INTEGER REFERENCES pedidos(id) ON DELETE SET NULL,
    registrado TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS movimientos_inventario (
    id SERIAL PRIMARY KEY,
    producto_id INTEGER REFERENCES productos(id) ON DELETE SET NULL,
    nombre_producto VARCHAR(255) NOT NULL,
    tipo VARCHAR(20) NOT NULL,
    cantidad INTEGER NOT NULL,
    costo_unitario NUMERIC(12,2) NOT NULL DEFAULT 0,
    precio_unitario NUMERIC(12,2) NOT NULL DEFAULT 0,
    nota TEXT NOT NULL DEFAULT '',
    caja_id INTEGER REFERENCES caja(id) ON DELETE SET NULL,
    fecha DATE NOT NULL DEFAULT CURRENT_DATE,
    registrado TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_caja_fecha ON caja(fecha);
CREATE INDEX IF NOT EXISTS idx_caja_pedido ON caja(pedido_id);
CREATE INDEX IF NOT EXISTS idx_mov_fecha ON movimientos_inventario(fecha);
ALTER TABLE pedidos ADD COLUMN IF NOT EXISTS responsable_taller VARCHAR(120) NOT NULL DEFAULT '';
ALTER TABLE pedidos ADD COLUMN IF NOT EXISTS fecha_compromiso_taller DATE;
CREATE TABLE IF NOT EXISTS pedido_eventos (
    id SERIAL PRIMARY KEY,
    pedido_id INTEGER NOT NULL REFERENCES pedidos(id) ON DELETE CASCADE,
    momento TIMESTAMP NOT NULL,
    evento VARCHAR(60) NOT NULL,
    estado VARCHAR(30),
    quien VARCHAR(120) NOT NULL DEFAULT '',
    nota TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_eventos_pedido ON pedido_eventos(pedido_id);

-- ------------------------------------------------------------------
-- Usuario limitado para la app (correr una sola vez; cambia la contraseña)
-- ------------------------------------------------------------------
-- CREATE ROLE app_talavera WITH LOGIN PASSWORD 'pon-aqui-una-frase-larga-y-tuya-2026';
-- GRANT CONNECT ON DATABASE neondb TO app_talavera;
-- GRANT USAGE ON SCHEMA public TO app_talavera;
-- GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_talavera;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO app_talavera;
-- ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_talavera;
-- ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO app_talavera;
