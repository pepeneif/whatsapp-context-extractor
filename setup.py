from setuptools import setup, find_packages

setup(
    name="whatsapp-context-extractor",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "click",
        "chromadb",
        "python-dateutil",
        "requests",
        "python-dotenv",
    ],
    entry_points={
        "console_scripts": [
            "wce=wce.cli:cli",
        ],
    },
    python_requires=">=3.9",
)
