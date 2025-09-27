#!/usr/bin/env python3

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="docmigrator",
    version="1.0.0",
    author="DocMigrator Team",
    author_email="team@docmigrator.com",
    description="Batch convert Microsoft Word documents to Markdown format",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/docmigrator/docmigrator",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Documentation",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "python-docx>=0.8.11",
        "python-doc>=0.1.0",
        "Pillow>=9.0.0",
        "PyYAML>=6.0",
        "click>=8.0.0",
        "colorama>=0.4.4",
        "tqdm>=4.64.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=1.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "docmigrator=docmigrator.cli:main",
        ],
    },
    include_package_data=True,
    package_data={
        "docmigrator": ["config/*.yaml"],
    },
)