from setuptools import find_packages
from setuptools import setup

with open("README.md", "r") as f:
    long_description = f.read()

setup(
    name="viecompy",
    version="2.0",
    description="Vienna Combination software",
    license="MIT",
    long_description=long_description,
    author="Lisa Kern",
    author_email="lisa.kern@tuwien.ac.at",
    url="https://www.tuwien.ac.at",
    packages=["viecompy", "viecompy.PROCESSING", "viecompy.FUNCTIONS", "viecompy.gui"],
    scripts=[
        "viecompy/main.py",
        "viecompy/start_gui.py",
    ],
)
