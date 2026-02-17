#!/usr/bin/env python3

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="deepfreeze-test-runner",
    version="1.0.0",
    author="Friday",
    author_email="friday@bwortman.us",
    description="Intelligent test runner for the deepfreeze Elasticsearch archival project",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/wortmanb/deepfreeze-test-runner",
    py_modules=["deepfreeze_test_runner"],
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Testing",
        "Topic :: Utilities",
    ],
    python_requires=">=3.8",
    install_requires=[
        # Zero dependencies - uses only stdlib
    ],
    entry_points={
        "console_scripts": [
            "deepfreeze-test-runner=deepfreeze_test_runner:main",
        ],
    },
    scripts=["deepfreeze-test-runner.py"],
)