# Talk to Doc - Frontend Configuration

## Environment Configuration

Este frontend usa variables de entorno para configurar la URL de la API. Los archivos de entorno se cargan automáticamente según el modo:

### Archivos de Entorno

- `.env.local` - Desarrollo local (prioridad más alta)
- `.env.production` - Producción
- `.env` - Configuración por defecto
- `.env.example` - Plantilla de configuración

### Variables de Entorno

- `VITE_API_URL` - URL base de la API
- `VITE_ENABLE_DEBUG` - Habilitar modo debug

### Configuración por Entorno

#### Desarrollo Local
```bash
# .env.local
VITE_API_URL=http://localhost:8082/api
VITE_ENABLE_DEBUG=true
```

#### Producción con Nginx (subdirectorio)
```bash
# .env.production
VITE_API_URL=/talk-to-doc/api
VITE_ENABLE_DEBUG=false
```

#### Producción (dominio raíz)
```bash
# .env.production
VITE_API_URL=/api
VITE_ENABLE_DEBUG=false
```

## Scripts de Build

```bash
# Desarrollo
npm run dev

# Build para producción
npm run build:prod

# Build con configuración actual
npm run build

# Preview del build
npm run preview
```

## Configuración de Nginx

Para servir desde un subdirectorio (`/talk-to-doc/`), asegúrate de que:

1. `vite.config.ts` tenga `base: '/talk-to-doc/'`
2. `.env.production` tenga `VITE_API_URL=/talk-to-doc/api`
3. La configuración de nginx pase las requests correctamente

## Troubleshooting

### Error: API calls van a `/api` en lugar de `/talk-to-doc/api`

**Solución**: Verifica que `VITE_API_URL=/talk-to-doc/api` en el archivo de entorno correcto.

### Error: 404 en assets estáticos

**Solución**: Verifica que `base: '/talk-to-doc/'` esté configurado en `vite.config.ts`.

### Error: CORS en producción

**Solución**: Configura `API_CORS_ORIGINS` en el backend para incluir tu dominio.