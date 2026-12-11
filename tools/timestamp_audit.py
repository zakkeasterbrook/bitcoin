from datetime import datetime, timezone, timedelta

ROWS = [
(64,'2009-02-11','23:30:54','22:37:54'),
(65,'2009-02-12','03:08:30','02:15:30'),
(66,'2009-02-12','08:40:53','07:47:53'),
(67,'2009-02-12','20:01:24','19:08:24'),
(68,'2009-02-12','21:01:03','20:08:03'),
(69,'2009-02-13','03:31:20','02:38:20'),
(70,'2009-02-13','07:12:18','06:19:18'),
(71,'2009-02-13','19:29:45','18:36:45'),
(72,'2009-02-13','19:45:41','18:52:41'),
]

if __name__ == '__main__':
    for ident, day, cet, archived in ROWS:
        correct = datetime.fromisoformat(day+'T'+cet).replace(tzinfo=timezone(timedelta(hours=1))).astimezone(timezone.utc)
        stored = datetime.fromisoformat(day+'T'+archived).replace(tzinfo=timezone.utc)
        delta = (stored-correct).total_seconds()
        assert delta == 420
        print(ident, correct.isoformat(), int(delta))
