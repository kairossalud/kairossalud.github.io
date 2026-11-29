# KAIROS Salud — web pública

## Cómo actualizar
1. Editá textos en `src/index.html` o `src/profesionales.html`, o los datos de contacto en el bloque `DATOS` de `build.py`.
2. Subí el cambio a GitHub (rama `main`). La publicación es automática (GitHub Actions).

## Versión de prueba vs. producción
- Mientras no haya dominio, el sitio se publica con `noindex` (Google no lo indexa).
- Cuando el dominio esté conectado: en `.github/workflows/deploy.yml` cambiar `python3 build.py` por `python3 build.py --produccion`.
- Cuando se apruebe la habilitación: en `build.py` poner `habilitacion_aprobada: True`.

## Presupuesto automático de consultorios
- `assets/presupuesto-consultorios.js` registra cada solicitud de la agenda en la planilla privada de KAIROS (Google Apps Script). Ahí se calcula el presupuesto, que queda "Pendiente de aprobación" hasta que una administradora lo apruebe y lo envíe por WhatsApp.
- Para activarlo: en `build.py`, completar `"presupuestos_url"` con la URL de la implementación "Público" del Apps Script (termina en `/exec`). Vacío = la agenda funciona solo con WhatsApp, como antes.
- Portal interno: www.kairossalud.com.ar/portal (lleva al panel de Google; solo entran las cuentas cargadas en ADMINS). La dirección del panel se cambia en `build.py` → `portal_url`.
- El código del Apps Script y del panel interno NO va en este repositorio.

## Qué NO va en este repositorio
- `portal-turnos.html` (portal interno). Va en un repositorio privado aparte.
- Datos de pacientes, contraseñas o tokens.
