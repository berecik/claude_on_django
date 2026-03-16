from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="claude-on-django",
    version="0.1.0",
    author="Adam Mańczuk",
    author_email="beret@hipisi.org.pl",
    description="Autonomous development framework for the Django-Bolt ecosystem",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/beret/claude_on_django",
    packages=find_packages(exclude=["tests*", "examples*"]),
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Framework :: Django",
    ],
    python_requires=">=3.12",
    install_requires=[
        "pydantic>=2.0",
        "pydantic-ai",
        "msgspec",
        "django",
    ],
    extras_require={
        "dev": [
            "pytest",
            "pytest-asyncio",
            "ruff",
            "hatch",
        ],
    },
    entry_points={
        "console_scripts": [
            # If there are any CLI scripts, they would go here
        ],
    },
)
