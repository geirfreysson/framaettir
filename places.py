"""Approximate coordinates (lat, lon) for birthplaces in forfedur.csv.

Hand-placed, not geocoded. Farms, towns and villages are placed on the spot;
parishes (-sókn), districts (-hreppur) and areas are placed at the parish
church or the middle of the area, so expect errors of up to ~10-15 km.

Keys are the `birthplace` column exactly as written in the CSV. Places outside
Iceland map to None and are left off the map.
"""

PLACES: dict[str, tuple[float, float] | None] = {
    # Höfuðborgarsvæðið / Gullbringusýsla / Kjós
    "Reykjavík": (64.146, -21.940),
    "Reykjavík, Gull.": (64.146, -21.940),
    "Seli, Reykjavíkursókn, Gull.": (64.145, -21.960),
    "Garðasókn, Gull.": (64.090, -21.980),
    "Álftanesi, Gull.": (64.100, -22.000),
    "Völlum, Kjalarneshr., Kjós.": (64.220, -21.780),
    "Laxárnesi í Kjós.": (64.250, -21.550),
    # Borgarfjörður / Mýrar
    "Akranesi": (64.320, -22.070),
    "Melasókn í Melasveit, Borg.": (64.450, -21.900),
    "Stafholtss., Mýr.": (64.700, -21.620),
    # Snæfellsnes
    "Búðum, Staðastaðarsókn, Snæf.": (64.820, -23.380),
    "Staðastaðarsókn, Snæf.": (64.830, -23.130),
    "Arnarstapa í Breiðuvíkurhr., Snæf.": (64.770, -23.620),
    "Stykkishólmi": (65.075, -22.730),
    "Berserkseyri, Snæf.": (64.980, -23.000),
    # Dalir / Barðastrandarsýslur
    "Hvítadal í Saurbæ, Dal.": (65.370, -21.900),
    "Flatey á Breiðafirði, A-Barð.": (65.375, -22.920),
    "Kollabúðum. Reykhólahr., A-Barð.": (65.600, -22.150),
    "Reykhólum, A-Barð.": (65.450, -22.200),
    "Sauðlauksdalssókn, V-Barð.": (65.550, -24.120),
    "Bíldudal": (65.685, -23.600),
    # Strandir
    "Þóroddsstöðum, Óspakseyrarsókn, Strand.": (65.330, -21.300),
    "Borðeyri í Hrútafirði, Strand.": (65.210, -21.100),
    "Fellssókn, Strand.": (65.530, -21.450),
    "Bæ á Selströnd, Árnessókn, Strand.": (65.700, -21.550),
    # Húnavatnssýslur
    "Efritorfastöðum, Staðarbakkasókn, V-Hún.": (65.300, -20.800),
    "Höskuldsstaðasókn, A-Hún.": (65.750, -20.170),
    "Höskuldsstöðum í Höskuldsstaðasókn, A-Hún.": (65.750, -20.170),
    # Skagafjörður
    "Hofssókn, Skag.": (65.900, -19.420),
    "Hofsósi": (65.900, -19.410),
    "Höfðasókn, Skag.": (65.950, -19.450),
    "Neðra-Ási í Hjaltadal, Skag.": (65.760, -19.200),
    "Hraunum í Fljótum, Skag.": (66.070, -19.070),
    "Hraunum í Fljótum, Holtssókn, Skag.": (66.070, -19.070),
    # Eyjafjörður
    "Akureyri": (65.683, -18.090),
    "Bitru, Glæsibæjarhr., Eyj.": (65.740, -18.170),
    "Hlöðum á Þelamörk, Eyj.": (65.730, -18.230),
    "Myrkársókn, Eyj.": (65.700, -18.450),
    "Stærri-Árskógssókn, Eyj.": (65.940, -18.350),
    "Hrafnagili í Þorvaldsdal, Stærri-Árskógarsókn, Eyj.": (65.930, -18.450),
    "Ytra-Hóli, Kaupangssókn, Eyj.": (65.630, -18.030),
    "Svertingsstöðum í Kaupangssveit, Eyj.": (65.600, -18.020),
    "Brekku í Kaupangssveit, Eyj.": (65.620, -18.030),
    "Þröm í Garðsárdal, Eyj.": (65.570, -17.950),
    "Sámsstöðum, Öngulsstaðahr., Eyj.": (65.580, -18.050),
    "Munkaþverársókn, Eyj.": (65.550, -18.080),
    "Vöglum, Hrafnagilshr., Eyj.": (65.550, -18.120),
    "Merkigili, Hrafnagilshr., Eyj.": (65.520, -18.160),
    "Völlum í Eyjafjarðarsveit": (65.500, -18.150),
    "Hólsgerði, Saurbæjarhr., Eyj.": (65.470, -18.200),
    "Saurbæjarsókn, Eyj.": (65.470, -18.220),
    "Miklagarðasókn, Eyj.": (65.440, -18.220),
    "Þormóðsstöðum í Sölvadal, Eyj.": (65.440, -18.150),
    "Hólum, Hólasókn, Eyj.": (65.430, -18.250),
    "Ytri-Villingadal í Saurbæjarhr., Eyj.": (65.420, -18.300),
    # Suður-Þingeyjarsýsla
    "Svalbarðssókn á Svalbarðsströnd, S-Þing.": (65.730, -18.080),
    "Gautsstöðum á Svalbarðsströnd, S-Þing.": (65.780, -18.070),
    "Grenivík, S-Þing.": (65.950, -18.180),
    "Hálssókn í Fnjóskadal, S-Þing.": (65.700, -17.850),
    "Illugastaðasókn, S-Þing.": (65.570, -17.880),
    "Reykjum í Illugastaðasókn, S-Þing.": (65.550, -17.900),
    "Ljósavatnssókn, S-Þing.": (65.710, -17.650),
    "Sigríðarstöðum í Ljósavatnsskarði, S-Þing.": (65.710, -17.720),
    "Helgastöðum í Reykjadal, S-Þing.": (65.730, -17.350),
    "Grenjaðarstaðarsókn, S-Þing.": (65.820, -17.370),
    "Reykjahlíð, Mývatnssveit, S-Þing.": (65.645, -16.910),
    # Austurland
    "Möðrudal": (65.370, -15.880),
    "Seyðisfirði": (65.260, -14.010),
    "Skógum í Mjóafirði, S-Múl.": (65.200, -13.850),
    "Mjóafjarðarsókn, S-Múl.": (65.200, -13.850),
    "Hólmasókn, S-Múl.": (65.030, -14.150),
    "Hólmasókn í Reyðarfirði, S-Múl.": (65.030, -14.150),
    "Karlsstöðum, Hólmasókn í Reyðarfirði, S-Múl.": (65.030, -14.100),
    # Skaftafellssýsla
    "Þykkvabæjarklaustursókn, V-Skaft.": (63.500, -18.350),
    "Heiði, Dyrhólahr., V-Skaft.": (63.430, -19.150),
    # Rangárvallasýsla
    "A-Eyjafjallahr., Rang.": (63.530, -19.600),
    "Holtssókn, Rang.": (63.560, -19.800),  # assumed Holt undir Eyjafjöllum
    "Holtssókn undir Eyjafjöllum, Rang.": (63.560, -19.800),
    "Stóradalssókn undir Eyjafjöllum, Rang.": (63.590, -19.950),
    "Hólmahjáleigu í A-Landeyjum, Rang.": (63.620, -20.120),
    "Voðmúlastaðasókn, Rang.": (63.660, -20.100),
    "Voðmúlastaðasókn, V-Landeyjar, Rang.": (63.660, -20.100),
    "Strandarhöfða, Rang.": (63.670, -20.280),
    "Ytra-Hóli í Landeyjum, Rang.": (63.680, -20.250),
    "Tungu í Landeyjum, Rang.": (63.690, -20.300),
    "Strönd, Rang.": (63.700, -20.350),
    "Strönd í Landeyjum, Rang.": (63.700, -20.350),
    "Gerðum, V-Landeyjarhr., Rang.": (63.700, -20.300),
    "Gerðum í V-Landeyjum, Rang.": (63.700, -20.300),
    "Sigluvíkursókn, Rang.": (63.720, -20.220),
    "Oddasókn, Rang.": (63.780, -20.400),
    "Galtarholti á Rangárvöllum, Rang.": (63.800, -20.300),
    "Kálfholtssókn, Rang.": (63.850, -20.550),
    "Vindási á Landi, Rang.": (63.980, -20.100),
    "Stóruvöllum á Landi, Rang.": (64.000, -20.050),
    # Árnessýsla
    "Efri-Gegnishólum, Árn.": (63.860, -20.920),
    "Skálholtssókn, Árn.": (64.130, -20.530),
    # Abroad
    "Holstein, Þýskalandi": None,
}
