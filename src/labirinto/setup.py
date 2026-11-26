from setuptools import setup

setup(
    name='labirinto',
    version='0.1.0',
    packages=['labirinto'],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/labirinto']),
        ('share/labirinto', ['package.xml']),
    ],
    install_requires=['setuptools'],
    entry_points={
        'console_scripts': [
            'parte1 = labirinto.parte1:main',
            'parte2 = labirinto.parte2:main',
        ],
    },
)
