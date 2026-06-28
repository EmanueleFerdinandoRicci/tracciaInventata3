from database.DB_connect import DBConnect
from model.artist import Artist
from model.edge import Edge
from model.genre import Genre


class DAO():

    @staticmethod
    def getDateRange():
        conn = DBConnect.get_connection()

        results = []

        cursor = conn.cursor(dictionary=True)
        query = """select distinct(i.InvoiceDate) as date
                   from invoice i
                   order by i.InvoiceDate"""

        cursor.execute(query)

        for row in cursor:
            results.append(row["date"])

        first = results[0]
        last = results[-1]

        cursor.close()
        conn.close()
        return first, last

    @staticmethod
    def getAllGenres():
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)
        query = """select g.*
                   from genre g"""

        cursor.execute(query)

        for row in cursor:
            result.append(Genre(**row))

        cursor.close()
        conn.close()
        return result

    @staticmethod
    def getAllNodes(date1,date2):
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)
        query = """select a.*
                    from artist a, album al, track t, invoiceline il, invoice i
                    where a.ArtistId = al.ArtistId and al.AlbumId = t.AlbumId and t.TrackId = il.TrackId
                    and il.InvoiceId = i.InvoiceId and i.InvoiceDate between %s and %s
                    group by a.ArtistId"""

        cursor.execute(query,(date1,date2,))

        for row in cursor:
            result.append(Artist(**row))

        cursor.close()
        conn.close()
        return result

    @staticmethod
    def getAllEdgesDiversi(genreId, idMap):
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)
        query = """select a1.id as id1, a2.id as id2, a1.numeroTracce as n1, a2.numeroTracce as n2
                    from (select a.ArtistId as id, count(t.TrackId) as numeroTracce
                    from artist a, album al, track t
                    where a.ArtistId = al.ArtistId and al.AlbumId = t.AlbumId and t.GenreId = %s
                    group by a.ArtistId ) a1,
                    (select a.ArtistId as id, count(t.TrackId) as numeroTracce
                    from artist a, album al, track t
                    where a.ArtistId = al.ArtistId and al.AlbumId = t.AlbumId and t.GenreId = %s
                    group by a.ArtistId ) a2
                    where a1.id != a2.id and a1.numeroTracce > a2.numeroTracce"""

        cursor.execute(query,(genreId,genreId,))

        for row in cursor:
            result.append(Edge(idMap[row["id1"]],idMap[row["id2"]], int(row["n1"]) - int(row["n2"])))

        cursor.close()
        conn.close()
        return result

    @staticmethod
    def getAllEdgesUguali(genreId, idMap):
        conn = DBConnect.get_connection()

        result = []

        cursor = conn.cursor(dictionary=True)
        query = """select a1.id as id1, a2.id as id2, a1.numeroTracce as n1, a2.numeroTracce as n2
                   from (select a.ArtistId as id, count(t.TrackId) as numeroTracce
                         from artist a, \
                              album al, \
                              track t
                         where a.ArtistId = al.ArtistId \
                           and al.AlbumId = t.AlbumId \
                           and t.GenreId = %s
                         group by a.ArtistId) a1,
                        (select a.ArtistId as id, count(t.TrackId) as numeroTracce
                         from artist a, \
                              album al, \
                              track t
                         where a.ArtistId = al.ArtistId \
                           and al.AlbumId = t.AlbumId \
                           and t.GenreId = %s
                         group by a.ArtistId) a2
                   where a1.id != a2.id and a1.numeroTracce = a2.numeroTracce"""

        cursor.execute(query, (genreId, genreId,))

        for row in cursor:
            result.append(Edge(idMap[row["id1"]], idMap[row["id2"]], int(row["n1"]) - int(row["n2"])))

        cursor.close()
        conn.close()
        return result
