from setuptools import find_packages, setup

with open("requirements.txt") as f:
    requirements = f.read().splitlines()

setup(
    name="agree-or-not",
    version="0.1.0",
    packages=find_packages(),  # This automatically detects "agree-or-not"
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "agree-or-not=agree_or_not.main:main",
        ],
    },
)
