#server.py

from base import create_app

app = create_app()

#punto de entrada principal de la aplicacion flask
#crea la instancia de la app y la ejecuta

if __name__ == '__main__':
    #ejecuta la aplicacion en modo debug
    app.run(port=5021, debug=True)
    
    #En el port que coloquen 5002 + el numero de la lista

