import simpy
from Nodo import *
from Canales.CanalRecorridos import *

# La unidad de tiempo
TICK = 1

class NodoConsenso(Nodo):
    ''' Implementa la interfaz de Nodo para el algoritmo de Consenso.'''

    def __init__(self, id_nodo, vecinos, canal_entrada, canal_salida):
        ''' Constructor de nodo que implemente el algoritmo de consenso. '''
        self.id_nodo = id_nodo
        self.vecinos = vecinos
        self.canal_entrada = canal_entrada
        self.canal_salida = canal_salida
        # Atributos extra
        self.V = [None] * (len(vecinos) + 1) # Llenamos la lista de Nodos
        self.V[id_nodo] = id_nodo
        self.New = set([id_nodo])
        self.rec_from = [None] * (len(vecinos) + 1)
        self.fallare = False      # Colocaremos esta en True si el nodo fallará
        self.lider = None         # La elección del lider.

    def consenso(self, env, f):
        '''El algoritmo de consenso.'''
        if self.id_nodo < f:
            self.fallare = True
            return

        rondas = f + 1
        vecinos_vivos = [v for v in self.vecinos if v >= f]

        for ronda in range(rondas):
            if len(self.New) > 0:
                yield env.timeout(TICK)
                yield self.canal_salida.envia(
                    {"de": self.id_nodo, "ronda": ronda, "New": set(self.New)},
                    vecinos_vivos
                )

            yield env.timeout(TICK)

            for j in vecinos_vivos:
                self.rec_from[j] = set()

            while self.canal_entrada.items:
                msg = yield self.canal_entrada.get()
                if msg["ronda"] == ronda:
                    self.rec_from[msg["de"]] = set(msg["New"])

            self.New = set()

            for j in vecinos_vivos:
                for k in self.rec_from[j]:
                    if self.V[k] is None:
                        self.V[k] = k
                        self.New.add(k)

        self.lider = next(val for val in self.V if val is not None)
