from pymongo import MongoClient
import json

try:
    cliente = MongoClient('localhost', 27017)
    database = cliente['prueba_2_db']
    collection = database['invitados'] #Pon el nombre de la coleccion que vayas a usar por cada json
    documento = collection.find()
    #for json in documento: # lo dejo en comentario para que no se este ejecutando los datos una y otra vez
    #    print(json)
except Exception as ex:
    print(f"Error durante la conexion: {ex}")
finally:
    print("Conexion Finalizada")


def Ingresar_Desde_JSON(ruta):
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)

    resultado = collection.insert_many(datos)
    print("IDs insertados:", resultado.inserted_ids)

#Ingresar_Desde_JSON("eventos.json")
#Ingresar_Desde_JSON("invitados.json")


def Busqueda_Simple(db):
    return list(db.eventos.find({"categoria" : "charla"}, {
        "codigo": 1,
        "nombre": 1,
        "fecha": 1,
        "lugar": 1,
        "categoria": 1,
        "_id": 0
    }))

#print(Busqueda_Simple(database))


def Busqueda_Con_Regex(db = database):
    return list(db["invitados"].find({"correo" : {"$regex" : "@contratista\\.cl", "$options" : "i"}},
                                {"_id" : 0}))

#print(Busqueda_Con_Regex())

def Busqueda_Subdocumento(db = database):
    return list(db["eventos"].aggregate([{
                "$project": {
                    "_id": 0,
                    "invitados": {
                        "$filter": {
                            "input": "$invitados",
                            "as": "invitado",
                            "cond": { "$eq": ["$$invitado.estado", "pendiente"] }}}}}]))

#print(Busqueda_Subdocumento())


def busqueda_lookup(db = database):
    return list(db["eventos"].aggregate([{"$unwind": "$invitados"},
                                         {"$match" : {"invitados.estado" : "rechazado"}},
                                    {"$lookup" : {
                                        "from" : "invitados",
                                        "localField" : "invitados.rut",
                                        "foreignField" : "rut",
                                        "as" : "personas_rechazadas"
                                    }},
                                    {"$unwind": "$personas_rechazadas"},
                                    {"$project" : {
                                        "_id" : 0,
                                        "nombre_invitado" : "$personas_rechazadas.nombre",
                                        "evento" : "$nombre",
                                        "estado" : "$invitados.estado"
                                    }}
                                    ]))

print(busqueda_lookup())