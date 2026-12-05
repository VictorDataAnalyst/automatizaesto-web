# AutomatizaEsto · Roadmap vivo

> Documento de trabajo. Marca con `[x]` lo que completes. Última revisión: 2026-12-01.
> Leyenda de prioridad: 🔴 urgente · 🟡 importante · 🟢 cuando toque.

---

## 0 · Ahora mismo (sin publicar)

- [ ] 🔴 **Push** de los 3 commits pendientes (Equipo mejorado, service worker v3, panel de proveedor).
- [ ] 🔴 **Corregir a Mariela a Gerente**: entrar a Equipo → elegir Marand → cambiar su rol de Dueño a Gerente.

---

## 1 · Operativo (depende de Victor · poco esfuerzo, alto impacto)

- [ ] 🔴 **Render fuera del plan free** (~USD 7/mes, plan Starter) o keep-alive.
      Es lo único que un cliente nota: ~50 s de arranque en frío. Antes de meter tráfico real.
- [ ] 🟡 **Correo de alertas**: variables en Render (Resend `RESEND_API_KEY`+`EMAIL_FROM`,
      o SMTP). Detalle en `agroquality/FASE0_PENDIENTES.md`.
- [ ] 🟢 Decidir regla para nuevos clientes: ¿primer usuario = "dueño" (actual) o "pendiente"?
- [x] ~~Aplicar migración 004 en Supabase~~ ✅ hecho.

---

## 2 · Producto Ae Quality (roadmap del Gantt)

- [x] ~~Fase 0: panel ejecutivo, motor de alertas, offline real~~ ✅ en producción.
- [x] ~~Trazabilidad de autoría (digitado_por / creado_por)~~ ✅
- [x] ~~Roles por empresa + panel de proveedor~~ ✅
- [ ] 🟡 **Fase 1 — AutomatizaEsto AI**: resumen ejecutivo diario + chat analista
      sobre datos reales. Arquitectura ya preparada (patrón intercambiable de proveedor).
      *El siguiente gran salto de producto.*
- [ ] 🟢 **Fase 2 — Anomalías y causas**: cartas de control estadísticas + explicación.
- [ ] 🟢 **Fase 3 — Predicción de rechazos**: requiere módulo de arribos/reclamos
      (cerrar ciclo origen→destino) + ~8 semanas de datos antes de entrenar.
- [ ] 🟡 **WhatsApp Business API** (Meta): trámite de 2–4 semanas. Iniciar pronto si se quiere.

---

## 3 · Web institucional (QA final de la Fase 2)

- [ ] 🟡 **Auto-hospedar fuentes** Sora e Inter (quitar dependencia de Google Fonts).
- [ ] 🟡 **Lighthouse en producción** apuntando a >95 en las 4 métricas.
      *Pendiente de medir de verdad — hoy es intención, no hecho.*
- [ ] 🟢 **Auditoría de accesibilidad** completa (WCAG AA).
- [ ] 🟢 **Blog**: publicar los dos artículos "próximamente" o quitarlos.
- [x] ~~OG image rediseñada en identidad Ion~~ ✅
- [x] ~~301 de /servicios/* antiguos~~ ✅

---

## 4 · Credibilidad y marca (depende de Victor)

- [ ] 🟡 **Testimonios reales con nombre** y logos de clientes (con permiso).
      *Lo más valioso que falta: sube la conversión más que cualquier diseño.*
- [ ] 🟢 **Sesión de fotografía real** en planta (shot-list en `assets/img-ae/LEEME-FOTOGRAFIA.md`).
- [ ] 🟡 **Registrar la marca en INDECOPI** (AutomatizaEsto + productos Ae).
- [ ] 🟢 **Conectar redes** que falten (sistema listo; solo LinkedIn configurado en `assets/ae.js`).
- [ ] 🟢 **Actualizar LinkedIn de empresa** con nombre nuevo, logo y banner (`assets/marca-ae/`).

---

## 5 · Estratégico

- [ ] **Segundo cliente de pago de Ae Quality** antes de abrir un producto nuevo *(acordado)*.

---

## Prioridad sugerida (lo próximo, en orden)

1. Push + corregir Mariela.
2. Render de pago — separa "demo" de "producto que un cliente usa".
3. Fase 1 de IA — lo que diferencia a Ae Quality en el mercado.
4. Un testimonio real de Marand con nombre.
