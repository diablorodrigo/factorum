// La grilla del video de 60 s, definida una sola vez: video.html la usa para las escenas y
// musica.py para los golpes. Todo cae en tramos de 2 s, que en las tres músicas son un compás
// (A: 12/8 con la negra con punto a 120; B: 4/4 a 120; C: dos negras a 60), así cada corte cae en
// un tiempo fuerte de cualquiera de las tres.
// Lo que va entre las llaves es JSON puro: musica.py lo lee tal cual.
// golpe: 0 nada, 1 chico, 2 medio, 3 grande.
window.GRILLA = {
  "duracion": 60,
  "tramo": 2,
  "escenas": [
    {"id": "papeles",      "t": 0,  "golpe": 0, "parte": "caos"},
    {"id": "cae",          "t": 4,  "golpe": 1, "parte": "caos"},
    {"id": "iva",          "t": 6,  "golpe": 1, "parte": "caos"},
    {"id": "hasta",        "t": 8,  "golpe": 1, "parte": "quiebre"},
    {"id": "logo",         "t": 10, "golpe": 3, "parte": "tema"},
    {"id": "lee",          "t": 14, "golpe": 2, "parte": "tema"},
    {"id": "controla",     "t": 20, "golpe": 2, "parte": "tema"},
    {"id": "constata",     "t": 24, "golpe": 2, "parte": "tema"},
    {"id": "revision",     "t": 28, "golpe": 2, "parte": "montaje"},
    {"id": "libro",        "t": 30, "golpe": 1, "parte": "montaje"},
    {"id": "conciliacion", "t": 32, "golpe": 2, "parte": "montaje"},
    {"id": "buscador",     "t": 34, "golpe": 1, "parte": "montaje"},
    {"id": "celular",      "t": 36, "golpe": 1, "parte": "montaje"},
    {"id": "tusdatos",     "t": 38, "golpe": 1, "parte": "subida"},
    {"id": "servidor",     "t": 40, "golpe": 3, "parte": "climax"},
    {"id": "cifras",       "t": 44, "golpe": 2, "parte": "climax"},
    {"id": "cierre",       "t": 48, "golpe": 3, "parte": "cierre"}
  ]
};
