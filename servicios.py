from supabase import create_client, Client
from modelos import Docente, PersonalTecnico, EquipoInformatico, Solicitud


class SupabaseService:
    def __init__(self, url: str, key: str):
        self.client: Client = create_client(url, key)

    # --- DOCENTE ---
    def registrar_docente(self, docente: Docente):
        res = self.client.table("docente").insert(docente.to_dict()).execute()
        docente.id_docente = res.data[0]["id_docente"]
        return res.data[0]

    def buscar_docente_por_dni(self, dni: str):
        res = self.client.table("docente").select("*").eq("dni", dni).execute()
        return res.data[0] if res.data else None

    def listar_docentes(self):
        return self.client.table("docente").select("*").execute().data

    # --- PERSONAL TECNICO ---
    def registrar_personal(self, personal: PersonalTecnico):
        res = self.client.table("personal_tecnico").insert(personal.to_dict()).execute()
        personal.id_personal_tecnico = res.data[0]["id_personal_tecnico"]
        return res.data[0]

    def buscar_personal_por_dni(self, dni: str):
        res = self.client.table("personal_tecnico").select("*").eq("dni", dni).execute()
        return res.data[0] if res.data else None

    def listar_personal(self):
        return self.client.table("personal_tecnico").select("*").execute().data

    # --- EQUIPOS INFORMATICOS ---
    def registrar_equipo(self, equipo: EquipoInformatico):
        res = self.client.table("equipos_informaticos").insert(equipo.to_dict()).execute()
        equipo.id_equipos = res.data[0]["id_equipos"]
        return res.data[0]

    def obtener_equipo(self, id_equipos: int):
        res = self.client.table("equipos_informaticos").select("*").eq("id_equipos", id_equipos).execute()
        return res.data[0] if res.data else None

    def listar_equipos(self, id_estado: int = None):
        query = self.client.table("equipos_informaticos").select("*")
        if id_estado is not None:
            query = query.eq("id_estado_equipos", id_estado)
        return query.execute().data

    def actualizar_estado_equipo(self, id_equipos: int, id_estado_equipos: int):
        res = (
            self.client.table("equipos_informaticos")
            .update({"id_estado_equipos": id_estado_equipos})
            .eq("id_equipos", id_equipos)
            .execute()
        )
        return res.data

    # --- SOLICITUD ---
    def crear_solicitud(self, solicitud: Solicitud):
        res = self.client.table("solicitud").insert(solicitud.to_dict()).execute()
        solicitud.id_solicitud = res.data[0]["id_solicitud"]
        return res.data[0]

    def listar_solicitudes(self, id_docente: int = None, id_estado: int = None):
        query = self.client.table("solicitud").select("*")
        if id_docente is not None:
            query = query.eq("id_docente", id_docente)
        if id_estado is not None:
            query = query.eq("id_estado_solicitud", id_estado)
        return query.execute().data

    def obtener_solicitud(self, id_solicitud: int):
        res = self.client.table("solicitud").select("*").eq("id_solicitud", id_solicitud).execute()
        return res.data[0] if res.data else None

    def actualizar_solicitud(self, id_solicitud: int, id_estado_solicitud: int, motivo: str = None):
        cambios = {"id_estado_solicitud": id_estado_solicitud}
        if motivo is not None:
            cambios["motivo"] = motivo
        res = (
            self.client.table("solicitud")
            .update(cambios)
            .eq("id_solicitud", id_solicitud)
            .execute()
        )
        return res.data