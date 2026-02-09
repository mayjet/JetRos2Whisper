from setuptools import setup

package_name = 'whisper_ros'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    install_requires=['setuptools'],
    entry_points={
        'console_scripts': [
            'whisper_realtime = whisper_ros.whisper_realtime:main',
        ],
    },
)