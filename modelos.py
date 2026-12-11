from datetime import datetime


class TipoPersonal:
    def __init__(self, nombre_tipo, descripcion="", id_tipo_personal=None):
        self.id_tipo_personal = id_tipo_personal
        self.nombre_tipo = nombre_tipo
        self.descripcion = descripcion


class TipoEquipo:
    def __init__(self, nombre_tipo, descripcion="", id_tipos_equipos=None):
        self.id_tipos_equipos = id_tipos_equipos
        self.nombre_tipo = nombre_tipo
        self.descripcion = descripcion


class EstadoEquipo:
    def __init__(self, nombre_estado, descripcion="", id_estado_equipos=None):
        self.id_estado_equipos = id_estado_equipos
        self.nombre_estado = nombre_estado
        self.descripcion = descripcion


class EstadoSolicitud:
    def __init__(self, nombre_estado, descripcion="", id_estado_solicitud=None):
        self.id_estado_solicitud = id_estado_solicitud
        self.nombre_estado = nombre_estado
        self.descripcion = descripcion


class Docente:
    def __init__(self, nombre, apellidos, especialidad, dni, id_docente=None):
        self.id_docente = id_docente
        self.nombre = nombre
        self.apellidos = apellidos
        self.especialidad = especialidad
        self.__dni = dni
        self.__solicitudes = []

    def get_dni(self):
        return self.__dni

    def set_dni(self, nuevo_dni):
        if nuevo_dni:
            self.__dni = nuevo_dni
            return True
        return False

    def solicitar_equipo(self, solicitud):
        self.__solicitudes.append(solicitud)
        return True

    def consultar_solicitud(self):
        return list(self.__solicitudes)

    def to_dict(self):
        data = {
            "nombre": self.nombre,
            "apellidos": self.apellidos,
            "especialidad": self.especialidad,
            "dni": self.__dni,
        }
        if self.id_docente is not None:
            data["id_docente"] = self.id_docente
        return data

    def __str__(self):
        return f"Docente: {self.nombre} {self.apellidos} - DNI: {self.__dni}"


class PersonalTecnico:
    def __init__(self, nombre, apellidos, dni, id_tipo_personal, id_personal_tecnico=None):
        self.id_personal_tecnico = id_personal_tecnico
        self.nombre = nombre
        self.apellidos = apellidos
        self.__dni = dni
        self.id_tipo_personal = id_tipo_personal

    def get_dni(self):
        return self.__dni

    def set_dni(self, nuevo_dni):
        if nuevo_dni:
            self.__dni = nuevo_dni
            return True
        return False

    def to_dict(self):
        data = {
            "nombre": self.nombre,
            "apellidos": self.apellidos,
            "dni": self.__dni,
            "id_tipo_personal": self.id_tipo_personal,
        }
        if self.id_personal_tecnico is not None:
            data["id_personal_tecnico"] = self.id_personal_tecnico
        return data

    def __str__(self):
        return f"Personal Técnico: {self.nombre} {self.apellidos} - DNI: {self.__dni}"


class PersonalAdministrativo(PersonalTecnico):
    def autorizar_solicitud(self, solicitud, id_estado_aprobado):
        solicitud.id_estado_solicitud = id_estado_aprobado
        return True

    def rechazar_solicitud(self, solicitud, id_estado_rechazado, motivo):
        solicitud.id_estado_solicitud = id_estado_rechazado
        solicitud.motivo = motivo
        return True

    def verificar_disponibilidad(self, equipo):
        return equipo.get_estado() == "Disponible"


class PracticanteRedes(PersonalTecnico):
    def asignar_equipo(self, equipo, id_estado_prestado):
        if equipo.get_estado() == "Disponible":
            equipo.set_estado("Prestado", id_estado_prestado)
            return True
        return False

    def registrar_devolucion(self, equipo, id_estado_disponible):
        if equipo.get_estado() == "Prestado":
            equipo.set_estado("Disponible", id_estado_disponible)
            return True
        return False


class EquipoInformatico:
    def __init__(self, marca, modelo, id_tipo_equipos, id_estado_equipos, id_equipos=None, estado_nombre="Disponible"):
        self.id_equipos = id_equipos
        self.marca = marca
        self.modelo = modelo
        self.id_tipo_equipos = id_tipo_equipos
        self.id_estado_equipos = id_estado_equipos
        self.__estado = estado_nombre

    def get_estado(self):
        return self.__estado

    def set_estado(self, nuevo_estado, nuevo_id_estado=None):
        estados_validos = ["Disponible", "Prestado", "Mantenimiento"]
        if nuevo_estado in estados_validos:
            self.__estado = nuevo_estado
            if nuevo_id_estado is not None:
                self.id_estado_equipos = nuevo_id_estado
            return True
        return False

    def to_dict(self):
        data = {
            "marca": self.marca,
            "modelo": self.modelo,
            "id_tipo_equipos": self.id_tipo_equipos,
            "id_estado_equipos": self.id_estado_equipos,
        }
        if self.id_equipos is not None:
            data["id_equipos"] = self.id_equipos
        return data

    def __str__(self):
        return f"{self.marca} {self.modelo} - Estado: {self.__estado}"


class Solicitud:
    def __init__(self, id_docente, id_personal_tecnico, id_equipos, motivo, id_estado_solicitud, fecha_solicitud=None, id_solicitud=None):
        self.id_solicitud = id_solicitud
        self.id_docente = id_docente
        self.id_personal_tecnico = id_personal_tecnico
        self.id_equipos = id_equipos
        self.fecha_solicitud = fecha_solicitud or datetime.now().isoformat()
        self.motivo = motivo
        self.id_estado_solicitud = id_estado_solicitud

    def to_dict(self):
        data = {
            "id_docente": self.id_docente,
            "id_personal_tecnico": self.id_personal_tecnico,
            "id_equipos": self.id_equipos,
            "fecha_solicitud": self.fecha_solicitud,
            "motivo": self.motivo,
            "id_estado_solicitud": self.id_estado_solicitud,
        }
        if self.id_solicitud is not None:
            data["id_solicitud"] = self.id_solicitud
        return data

    def __str__(self):
        return f"Solicitud #{self.id_solicitud} - Equipo: {self.id_equipos} - Motivo: {self.motivo}"