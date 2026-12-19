cmake_minimum_required(VERSION 3.16)
project(EcoTwinAI LANGUAGES CXX)
add_executable(ecotwin main.cpp)
target_compile_features(ecotwin PRIVATE cxx_std_17)
