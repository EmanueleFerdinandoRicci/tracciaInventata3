import copy

import networkx as nx

from database.DAO import DAO


class Model:
    def __init__(self):
        self._graph = nx.DiGraph()
        self._artists = []
        self._idMapA = {}
        self._bestPath = []
        self._bestScore = 0

    def getAllGenres(self):
        return DAO.getAllGenres()

    def getNodes(self):
        return self._artists

    def getDateRange(self):
        return DAO.getDateRange()

    def buildGraph(self, date1,date2,genreId):
        self._graph.clear()
        self._idMapA.clear()
        self._artists = DAO.getAllNodes(date1,date2)
        for a in self._artists:
            self._idMapA[a.ArtistId] = a
        self._graph.add_nodes_from(self._artists)

        allEdgesD = DAO.getAllEdgesDiversi(genreId,self._idMapA)
        for e in allEdgesD:
            if e.a1 in self._artists and e.a2 in self._artists:
                self._graph.add_edge(e.a1, e.a2, weight=e.peso)

        allEdgesU = DAO.getAllEdgesUguali(genreId, self._idMapA)
        for e in allEdgesU:
            if e.a1 in self._artists and e.a2 in self._artists:
                self._graph.add_edge(e.a1, e.a2, weight=e.peso)

    def getGraphDetails(self):
        return len(self._graph.nodes), len(self._graph.edges)

    def getNodiConMaggiorNumArchiUscenti(self):
        nodi_con_peso_max = []
        for n in self._graph.nodes:
            score = 0
            for e in self._graph.successors(n):
                score += int(self._graph[n][e]['weight'])
            nodi_con_peso_max.append((n, score))

        nodi_con_peso_max.sort(key=lambda x: x[1], reverse=True)
        return nodi_con_peso_max[0:5]

    def getBestPath(self, minP, start, end):
        self._bestPath = []
        self._bestScore = 0
        start_node = self._idMapA[int(start)]
        end_node = self._idMapA[int(end)]
        parziale = [start_node]
        self._ricorsione(parziale, int(minP), end_node)
        return self._bestPath, self._bestScore

    def _ricorsione(self, parziale, minP, end):
        if len(self._bestPath) > 0 and len(parziale) >= len(self._bestPath):
            return

        if parziale[-1].ArtistId == end.ArtistId:
            if len(self._bestPath) == 0 or len(parziale) < len(self._bestPath):
                self._bestPath = copy.deepcopy(parziale)
                self._bestScore = self._getScore(parziale)


        ultimo = parziale[-1]
        vicini = list(self._graph.successors(ultimo))
        for vicino in vicini:
            if vicino not in parziale:
                peso_arco = int(self._graph[ultimo][vicino]['weight'])
                if peso_arco > int(minP):
                    parziale.append(vicino)
                    self._ricorsione(parziale, minP, end)
                    parziale.pop()

    def _getScore(self, parziale):
        score = 0
        for i in range(0, len(parziale) - 1):
            score += float(self._graph[parziale[i]][parziale[i + 1]]["weight"])
        return score