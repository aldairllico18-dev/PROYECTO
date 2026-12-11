# app.py
# Capa 3 (Vista Web): Sistema de Registro de Equipos Informáticos con Streamlit
import streamlit as st
from modelos import (
    Docente,
    PersonalAdministrativo,
    PracticanteRedes,
    EquipoInformatico,
    Solicitud,
)
from servicios import SupabaseService

SUPABASE_URL = st.secrets["SUPABASE_URL"]
SUPABASE_KEY = st.secrets["SUPABASE_KEY"]

ESTADOS_EQUIPO = {1: "Disponible", 2: "Prestado", 3: "Mantenimiento"}
ESTADOS_SOLICITUD = {1: "Pendiente", 2: "Aprobada", 3: "Rechazada"}
TIPOS_EQUIPO = {1: "Laptop", 2: "Proyector"}

st.set_page_config(
    page_title="Registro de Equipos Informáticos",
    page_icon="💻",
    layout="wide",
)


@st.cache_resource
def get_service():
    return SupabaseService(SUPABASE_URL, SUPABASE_KEY)


db = get_service()

if "usuario" not in st.session_state:
    st.session_state.usuario = None


# ==========================================
# PANTALLA DE ACCESO (LOGIN / REGISTRO)
# ==========================================
if st.session_state.usuario is None:
    st.title("💻 Sistema de Registro de Equipos Informáticos")
    tab_login, tab_doc, tab_pers = st.tabs(
        ["🔑 Iniciar Sesión", "👨‍🏫 Registrar Docente", "🧑‍🔧 Registrar Personal Técnico"]
    )

    with tab_login:
        with st.form("form_login"):
            dni = st.text_input("Ingresa tu DNI")
            if st.form_submit_button("Ingresar", type="primary"):
                if not dni.strip():
                    st.warning("Ingresa tu DNI.")
                else:
                    doc = db.buscar_docente_por_dni(dni.strip())
                    if doc:
                        st.session_state.usuario = {"rol": "docente", "datos": doc}
                        st.rerun()
                    pers = db.buscar_personal_por_dni(dni.strip())
                    if pers:
                        rol = "admin" if pers["id_tipo_personal"] == 1 else "practicante"
                        st.session_state.usuario = {"rol": rol, "datos": pers}
                        st.rerun()
                    st.error("❌ DNI no encontrado. Regístrate primero.")

    with tab_doc:
        with st.form("form_reg_docente", clear_on_submit=True):
            nom = st.text_input("Nombre")
            ape = st.text_input("Apellidos")
            esp = st.text_input("Especialidad")
            dni = st.text_input("DNI")
            if st.form_submit_button("Registrar Docente"):
                if not nom.strip() or not ape.strip() or not dni.strip():
                    st.warning("Completa nombre, apellidos y DNI.")
                else:
                    try:
                        nuevo = Docente(nom.strip(), ape.strip(), esp.strip(), dni.strip())
                        db.registrar_docente(nuevo)
                        st.success(f"✅ Docente registrado. Ya puedes iniciar sesión con el DNI {dni}.")
                    except Exception as e:
                        if "23505" in str(e):
                            st.warning("Ese DNI ya está registrado. Usa la pestaña Iniciar Sesión.")
                        else:
                            st.error(f"❌ Error: {e}")

    with tab_pers:
        with st.form("form_reg_personal", clear_on_submit=True):
            nom = st.text_input("Nombre")
            ape = st.text_input("Apellidos")
            dni = st.text_input("DNI")
            tipo_txt = st.selectbox("Cargo / Rol", ["Personal Administrativo", "Practicante de Redes"])
            if st.form_submit_button("Registrar Personal"):
                if not nom.strip() or not ape.strip() or not dni.strip():
                    st.warning("Completa nombre, apellidos y DNI.")
                else:
                    try:
                        if tipo_txt == "Personal Administrativo":
                            nuevo = PersonalAdministrativo(nom.strip(), ape.strip(), dni.strip(), 1)
                        else:
                            nuevo = PracticanteRedes(nom.strip(), ape.strip(), dni.strip(), 2)
                        db.registrar_personal(nuevo)
                        st.success(f"✅ {tipo_txt} registrado. Ya puedes iniciar sesión con el DNI {dni}.")
                    except Exception as e:
                        if "23505" in str(e):
                            st.warning("Ese DNI ya está registrado. Usa la pestaña Iniciar Sesión.")
                        else:
                            st.error(f"❌ Error: {e}")

    st.stop()


# ==========================================
# BARRA LATERAL (MENÚ SEGÚN ROL)
# ==========================================
usuario = st.session_state.usuario
rol = usuario["rol"]
datos_u = usuario["datos"]

nombres_rol = {
    "docente": "👨‍🏫 Docente",
    "admin": "🧑‍💼 Personal Administrativo",
    "practicante": "🧑‍🔧 Practicante de Redes",
}

st.sidebar.title("💻 Equipos Informáticos")
st.sidebar.success(f"{nombres_rol[rol]}\n\n**{datos_u['nombre']} {datos_u['apellidos']}**")

if rol == "docente":
    opciones_menu = ["📝 Solicitar Equipo", "📋 Mis Solicitudes"]
elif rol == "admin":
    opciones_menu = ["✅ Autorizar Solicitudes", "💻 Disponibilidad de Equipos", "📊 Reportes"]
else:
    opciones_menu = ["💻 Equipos e Inventario", "📦 Entregar y Devolver", "📊 Reportes"]

opcion = st.sidebar.radio("Menú Principal", opciones_menu)

if st.sidebar.button("🚪 Cerrar Sesión"):
    st.session_state.usuario = None
    st.rerun()


# ==========================================
# VISTAS DE DOCENTE
# ==========================================
if opcion == "📝 Solicitar Equipo":
    st.header("📝 Solicitar Equipo Informático")
    equipos_disp = db.listar_equipos(id_estado=1)
    personal = db.listar_personal()

    if not equipos_disp:
        st.info("No hay equipos disponibles en este momento.")
    elif not personal:
        st.warning("No hay personal técnico registrado para atender solicitudes.")
    else:
        with st.form("form_solicitud", clear_on_submit=True):
            map_eq = {
                f"ID {e['id_equipos']} | {TIPOS_EQUIPO.get(e['id_tipo_equipos'], 'Equipo')} - {e['marca']} {e['modelo']}": e
                for e in equipos_disp
            }
            eq_sel = map_eq[st.selectbox("Equipo Disponible", list(map_eq.keys()))]

            map_pers = {
                f"ID {p['id_personal_tecnico']} | {p['nombre']} {p['apellidos']} ({'Admin' if p['id_tipo_personal'] == 1 else 'Practicante'})": p
                for p in personal
            }
            pers_sel = map_pers[st.selectbox("Personal Técnico Asignado", list(map_pers.keys()))]
            motivo = st.text_area("Motivo de la solicitud")

            if st.form_submit_button("Enviar Solicitud", type="primary"):
                if not motivo.strip():
                    st.warning("Ingresa el motivo de la solicitud.")
                else:
                    doc_obj = Docente(
                        datos_u["nombre"], datos_u["apellidos"],
                        datos_u["especialidad"], datos_u["dni"], datos_u["id_docente"]
                    )
                    sol = Solicitud(
                        doc_obj.id_docente,
                        pers_sel["id_personal_tecnico"],
                        eq_sel["id_equipos"],
                        motivo.strip(),
                        id_estado_solicitud=1,
                    )
                    res = db.crear_solicitud(sol)
                    doc_obj.solicitar_equipo(sol)
                    st.success(f"✅ Solicitud #{res['id_solicitud']} enviada en estado Pendiente.")

elif opcion == "📋 Mis Solicitudes":
    st.header("📋 Mis Solicitudes")
    mis_sol = db.listar_solicitudes(id_docente=datos_u["id_docente"])
    if not mis_sol:
        st.info("Aún no tienes solicitudes registradas.")
    else:
        equipos_map = {e["id_equipos"]: f"{e['marca']} {e['modelo']}" for e in db.listar_equipos()}
        tabla = [
            {
                "ID": s["id_solicitud"],
                "Equipo": equipos_map.get(s["id_equipos"], s["id_equipos"]),
                "Fecha": s["fecha_solicitud"][:19].replace("T", " "),
                "Motivo": s["motivo"],
                "Estado": ESTADOS_SOLICITUD.get(s["id_estado_solicitud"], "Desconocido"),
            }
            for s in mis_sol
        ]
        st.dataframe(tabla, use_container_width=True)


# ==========================================
# VISTAS DE PERSONAL ADMINISTRATIVO
# ==========================================
elif opcion == "✅ Autorizar Solicitudes":
    st.header("✅ Gestión de Solicitudes Pendientes")
    pendientes = db.listar_solicitudes(id_estado=1)

    if not pendientes:
        st.info("No hay solicitudes pendientes por revisar.")
    else:
        docentes_map = {d["id_docente"]: f"{d['nombre']} {d['apellidos']}" for d in db.listar_docentes()}
        equipos_map = {e["id_equipos"]: e for e in db.listar_equipos()}

        tabla_pend = [
            {
                "ID": s["id_solicitud"],
                "Docente": docentes_map.get(s["id_docente"], s["id_docente"]),
                "Equipo": f"{equipos_map[s['id_equipos']]['marca']} {equipos_map[s['id_equipos']]['modelo']}"
                if s["id_equipos"] in equipos_map else s["id_equipos"],
                "Motivo": s["motivo"],
            }
            for s in pendientes
        ]
        st.dataframe(tabla_pend, use_container_width=True)

        st.divider()
        map_sol = {f"Solicitud #{s['id_solicitud']} - {docentes_map.get(s['id_docente'], '')}": s for s in pendientes}
        sol_sel = map_sol[st.selectbox("Selecciona una solicitud", list(map_sol.keys()))]
        eq_data = equipos_map[sol_sel["id_equipos"]]

        admin_obj = PersonalAdministrativo(
            datos_u["nombre"], datos_u["apellidos"], datos_u["dni"], 1, datos_u["id_personal_tecnico"]
        )
        equipo_obj = EquipoInformatico(
            eq_data["marca"], eq_data["modelo"], eq_data["id_tipo_equipos"],
            eq_data["id_estado_equipos"], eq_data["id_equipos"],
            ESTADOS_EQUIPO[eq_data["id_estado_equipos"]]
        )
        sol_obj = Solicitud(
            sol_sel["id_docente"], sol_sel["id_personal_tecnico"], sol_sel["id_equipos"],
            sol_sel["motivo"], sol_sel["id_estado_solicitud"], sol_sel["fecha_solicitud"], sol_sel["id_solicitud"]
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("✅ Autorizar Solicitud", type="primary"):
                if not admin_obj.verificar_disponibilidad(equipo_obj):
                    st.error("❌ El equipo ya no está Disponible.")
                else:
                    admin_obj.autorizar_solicitud(sol_obj, id_estado_aprobado=2)
                    db.actualizar_solicitud(sol_sel["id_solicitud"], 2)
                    st.success("✅ Solicitud aprobada. Lista para entrega por el Practicante.")
                    st.rerun()
        with col2:
            motivo_rec = st.text_input("Motivo de rechazo (si se rechaza)")
            if st.button("❌ Rechazar Solicitud"):
                if not motivo_rec.strip():
                    st.warning("Escribe el motivo del rechazo.")
                else:
                    admin_obj.rechazar_solicitud(sol_obj, id_estado_rechazado=3, motivo=motivo_rec.strip())
                    db.actualizar_solicitud(sol_sel["id_solicitud"], 3, motivo=motivo_rec.strip())
                    st.success("Solicitud rechazada.")
                    st.rerun()

elif opcion == "💻 Disponibilidad de Equipos":
    st.header("💻 Disponibilidad de Equipos")
    equipos = db.listar_equipos()
    if not equipos:
        st.info("No hay equipos registrados.")
    else:
        tabla = [
            {
                "ID": e["id_equipos"],
                "Tipo": TIPOS_EQUIPO.get(e["id_tipo_equipos"], "Equipo"),
                "Marca": e["marca"],
                "Modelo": e["modelo"],
                "Estado": ESTADOS_EQUIPO.get(e["id_estado_equipos"], "Desconocido"),
            }
            for e in equipos
        ]
        st.dataframe(tabla, use_container_width=True)


# ==========================================
# VISTAS DE PRACTICANTE DE REDES
# ==========================================
elif opcion == "💻 Equipos e Inventario":
    st.header("💻 Gestión de Equipos e Inventario")
    tab1, tab2, tab3 = st.tabs(["📋 Ver Inventario", "➕ Registrar Equipo", "🔧 Cambiar Estado"])

    with tab1:
        equipos = db.listar_equipos()
        if equipos:
            tabla = [
                {
                    "ID": e["id_equipos"],
                    "Tipo": TIPOS_EQUIPO.get(e["id_tipo_equipos"], "Equipo"),
                    "Marca": e["marca"],
                    "Modelo": e["modelo"],
                    "Estado": ESTADOS_EQUIPO.get(e["id_estado_equipos"], "Desconocido"),
                }
                for e in equipos
            ]
            st.dataframe(tabla, use_container_width=True)
        else:
            st.info("No hay equipos registrados aún.")

    with tab2:
        with st.form("form_equipo", clear_on_submit=True):
            marca = st.text_input("Marca (Ej. HP, Lenovo, Epson)")
            modelo = st.text_input("Modelo (Ej. ProBook 450)")
            tipo_txt = st.selectbox("Tipo de Equipo", ["Laptop", "Proyector"])
            id_tipo = 1 if tipo_txt == "Laptop" else 2
            if st.form_submit_button("Guardar Equipo", type="primary"):
                if not marca.strip() or not modelo.strip():
                    st.warning("Completa la marca y el modelo.")
                else:
                    nuevo = EquipoInformatico(marca.strip(), modelo.strip(), id_tipo, id_estado_equipos=1)
                    db.registrar_equipo(nuevo)
                    st.success(f"✅ Equipo {marca} {modelo} registrado como Disponible.")

    with tab3:
        equipos = db.listar_equipos()
        if not equipos:
            st.info("No hay equipos registrados.")
        else:
            map_eq = {f"ID {e['id_equipos']} | {e['marca']} {e['modelo']} ({ESTADOS_EQUIPO[e['id_estado_equipos']]})": e for e in equipos}
            eq_sel = map_eq[st.selectbox("Selecciona el equipo", list(map_eq.keys()))]
            nuevo_est = st.selectbox("Nuevo Estado", ["Disponible", "Mantenimiento"])
            id_est = 1 if nuevo_est == "Disponible" else 3
            if st.button("Actualizar Estado"):
                db.actualizar_estado_equipo(eq_sel["id_equipos"], id_est)
                st.success(f"✅ Estado actualizado a {nuevo_est}.")
                st.rerun()

elif opcion == "📦 Entregar y Devolver":
    st.header("📦 Asignación y Devolución de Equipos")
    tab_ent, tab_dev = st.tabs(["📤 Asignar Equipo (Aprobadas)", "📥 Registrar Devolución (Prestados)"])

    pract_obj = PracticanteRedes(
        datos_u["nombre"], datos_u["apellidos"], datos_u["dni"], 2, datos_u["id_personal_tecnico"]
    )

    with tab_ent:
        aprobadas = db.listar_solicitudes(id_estado=2)
        equipos_map = {e["id_equipos"]: e for e in db.listar_equipos()}
        pendientes_entrega = [
            s for s in aprobadas
            if s["id_equipos"] in equipos_map and equipos_map[s["id_equipos"]]["id_estado_equipos"] == 1
        ]

        if not pendientes_entrega:
            st.info("No hay solicitudes aprobadas pendientes de entrega.")
        else:
            map_ent = {
                f"Solicitud #{s['id_solicitud']} | Equipo ID {s['id_equipos']} ({equipos_map[s['id_equipos']]['marca']} {equipos_map[s['id_equipos']]['modelo']})": s
                for s in pendientes_entrega
            }
            sol_sel = map_ent[st.selectbox("Selecciona solicitud aprobada", list(map_ent.keys()))]
            eq_data = equipos_map[sol_sel["id_equipos"]]
            equipo_obj = EquipoInformatico(
                eq_data["marca"], eq_data["modelo"], eq_data["id_tipo_equipos"],
                eq_data["id_estado_equipos"], eq_data["id_equipos"], ESTADOS_EQUIPO[eq_data["id_estado_equipos"]]
            )
            if st.button("📤 Entregar Equipo (Marcar como Prestado)", type="primary"):
                if pract_obj.asignar_equipo(equipo_obj, id_estado_prestado=2):
                    db.actualizar_estado_equipo(eq_data["id_equipos"], 2)
                    st.success("✅ Equipo entregado y marcado como Prestado.")
                    st.rerun()

    with tab_dev:
        prestados = db.listar_equipos(id_estado=2)
        if not prestados:
            st.info("No hay equipos prestados actualmente.")
        else:
            map_dev = {f"ID {e['id_equipos']} | {e['marca']} {e['modelo']}": e for e in prestados}
            eq_data = map_dev[st.selectbox("Selecciona el equipo devuelto", list(map_dev.keys()))]
            equipo_obj = EquipoInformatico(
                eq_data["marca"], eq_data["modelo"], eq_data["id_tipo_equipos"],
                eq_data["id_estado_equipos"], eq_data["id_equipos"], ESTADOS_EQUIPO[eq_data["id_estado_equipos"]]
            )
            if st.button("📥 Registrar Devolución (Marcar Disponible)", type="primary"):
                if pract_obj.registrar_devolucion(equipo_obj, id_estado_disponible=1):
                    db.actualizar_estado_equipo(eq_data["id_equipos"], 1)
                    st.success("✅ Devolución registrada. Equipo Disponible.")
                    st.rerun()


# ==========================================
# REPORTES GERENCIALES Y ANALÍTICA
# ==========================================
elif opcion == "📊 Reportes":
    st.header("📊 Reportes del Sistema")
    equipos = db.listar_equipos()
    solicitudes = db.listar_solicitudes()
    docentes = db.listar_docentes()

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Equipos", len(equipos))
    k2.metric("Equipos Disponibles", sum(1 for e in equipos if e["id_estado_equipos"] == 1))
    k3.metric("Equipos Prestados", sum(1 for e in equipos if e["id_estado_equipos"] == 2))
    k4.metric("Total Solicitudes", len(solicitudes))

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("💻 Equipos por Estado")
        conteo_eq = {nombre: sum(1 for e in equipos if e["id_estado_equipos"] == k) for k, nombre in ESTADOS_EQUIPO.items()}
        st.bar_chart(conteo_eq)
    with c2:
        st.subheader("📝 Solicitudes por Estado")
        conteo_sol = {nombre: sum(1 for s in solicitudes if s["id_estado_solicitud"] == k) for k, nombre in ESTADOS_SOLICITUD.items()}
        st.bar_chart(conteo_sol)

    if solicitudes:
        st.divider()
        doc_map = {d["id_docente"]: f"{d['nombre']} {d['apellidos']}" for d in docentes}
        eq_map = {e["id_equipos"]: f"{e['marca']} {e['modelo']}" for e in equipos}
        filas = [
            {
                "ID": s["id_solicitud"],
                "Docente": doc_map.get(s["id_docente"], s["id_docente"]),
                "Equipo": eq_map.get(s["id_equipos"], s["id_equipos"]),
                "Estado": ESTADOS_SOLICITUD.get(s["id_estado_solicitud"], ""),
                "Motivo": s["motivo"],
            }
            for s in solicitudes
        ]
        st.dataframe(filas, use_container_width=True)

        csv = "ID,Docente,Equipo,Estado,Motivo\n" + "\n".join(
            f"{r['ID']},{r['Docente']},{r['Equipo']},{r['Estado']},{r['Motivo']}" for r in filas
        )
        st.download_button(
            "⬇️ Descargar Reporte de Solicitudes (CSV)",
            data=csv,
            file_name="reporte_solicitudes.csv",
            mime="text/csv",
        )