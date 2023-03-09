import pygmt


def test_make_worldmap():
    region = [131, 151, 34, 51]
    lons = [135, 136, 145, 146]
    lats = [40, 45, 36, 49]
    fig = pygmt.Figure()
    fig.basemap(region=region, projection="M15c", frame=True)
    fig.coast(land="black", water="skyblue")
    fig.plot(
        x=lons,
        y=lats,
        style="c0.3c",
        fill="white",
        pen="black",
    )
    # fig.show()  # if called, the test cannot continue: file is opened in external program
