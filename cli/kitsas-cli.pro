!equals(QT_MAJOR_VERSION, 6): error("kitsas-cli requires Qt 6")

TEMPLATE = app
TARGET = kitsas-cli
QT = core
CONFIG += console c++17
CONFIG -= app_bundle
SOURCES = main.cpp
