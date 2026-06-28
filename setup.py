from setuptools import setup, find_packages

setup(
    name="cdp_lib",
    version="0.1.0",
    description="Chrome DevTools Protocol client + browser helpers (multi-projet)",
    packages=find_packages(),
    install_requires=["websocket-client>=1.0"],
    python_requires=">=3.8",
)
