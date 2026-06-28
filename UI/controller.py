import datetime

import flet as ft


class Controller:
    def __init__(self, view, model):
        # the view, with the graphical elements of the UI
        self._view = view
        # the model, which implements the logic of the program and holds the data
        self._model = model

    def fillDDGenre(self):
        genres = self._model.getAllGenres()
        for g in genres:
            self._view._ddGenre.options.append(
                ft.dropdown.Option(key=str(g.GenreId), text=g.Name)
            )
        self._view.update_page()

    def handleCreaGrafo(self, e):
        genre_id = self._view._ddGenre.value

        if genre_id is None:
            self._view.create_alert("Seleziona un genere!")
            return
        date1 = self._view._dp1.value
        date2 = self._view._dp2.value
        self._model.buildGraph(date1, date2, genre_id)
        n_nodi, n_archi = self._model.getGraphDetails()

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(ft.Text(f"Grafo correttamente creato:"))
        self._view.txt_result.controls.append(ft.Text(f"Numero di nodi: {n_nodi}"))
        self._view.txt_result.controls.append(ft.Text(f"Numero di archi: {n_archi}"))

        nodiArchi = self._model.getNodiConMaggiorNumArchiUscenti()
        self._view.txt_result.controls.append(
            ft.Text("Top 5 nodi con più archi:")
        )
        for p in nodiArchi:
            self._view.txt_result.controls.append(
                ft.Text(f"{p[0]} - score: {p[1]}")
            )
        self.fillDDArtist()

        self._view.update_page()

    def handleCercaCammino(self,e):
        if self._view._txtMin == "":
            self._view.txt_result.controls.clear()
            self._view.txt_result.controls.append(
                ft.Text("Inserire un valore numerico in min", color="red")
            )
            self._view.update_page()
            return

        try:
            minP = int(self._view._txtMin.value)
        except ValueError:
            self._view.txt_result.controls.clear()
            self._view.txt_result.controls.append(
                ft.Text("Inserire un valore numerico in min", color="red")
            )
            self._view.update_page()
            return

        path, score = self._model.getBestPath(minP, self._view._ddArtistStart.value, self._view._ddArtistEnd.value)

        if len(path) == 0:
            self._view.txt_result.controls.clear()
            self._view.txt_result.controls.append(
                ft.Text(
                    f"Non ho trovato un cammino tra {self._view._ddArtistStart.value} e {self._view._ddArtistEnd.value}")
            )
            self._view.update_page()
            return

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(
            ft.Text(
                f"Ecco il cammino migliore tra {self._view._ddArtistStart.value} e {self._view._ddArtistEnd.value}")
        )
        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(
            ft.Text(f"Il numero di nodi passati è {len(path)}")
        )
        for p in path:
            self._view.txt_result.controls.append(
                ft.Text(f"{p}")
            )
        self._view.txt_result.controls.append(
            ft.Text(f"Score: {score}")
        )
        self._view.update_page()

    def setDates(self):
        first, last = self._model.getDateRange()

        self._view._dp1.first_date = datetime.date(first.year, first.month, first.day)
        self._view._dp1.last_date = datetime.date(last.year, last.month, last.day)
        self._view._dp1.current_date = datetime.date(first.year, first.month, first.day)

        self._view._dp2.first_date = datetime.date(first.year, first.month, first.day)
        self._view._dp2.last_date = datetime.date(last.year, last.month, last.day)
        self._view._dp2.current_date = datetime.date(last.year, last.month, last.day)

    def fillDDArtist(self):
        nodes = self._model.getNodes()
        for n in nodes:
            self._view._ddArtistStart.options.append(
                ft.dropdown.Option(key=str(n.ArtistId), text=n.Name)
            )
            self._view._ddArtistEnd.options.append(
                ft.dropdown.Option(key=str(n.ArtistId), text=n.Name)
            )
        self._view.update_page()