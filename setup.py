from setuptools import setup, find_packages

setup(
    name="genar-pader-generator",
    version="1.0.0",
    author="GenAR Challenge Participant",
    description="PADER Report Generator using Hugging Face Transformers",
    packages=find_packages(),
    install_requires=[
        "pandas>=1.5.0",
        "numpy>=1.23.0",
        "transformers>=4.30.0",
        "torch>=2.0.0",
        "accelerate>=0.20.0",
    ],
    entry_points={
        "console_scripts": [
            "genar-report=src.main_hf:main",
        ],
    },
    python_requires=">=3.8",
)