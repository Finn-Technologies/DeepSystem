cmake_minimum_required(VERSION 3.22)
project(DeepSystemBench LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)
find_package(Qt6 REQUIRED COMPONENTS Network Widgets)

set(FSRC "" CACHE PATH "Source tree root containing apps/deepsystem and src")
set(BENCH_RUNNER "" CACHE FILEPATH "Path to runner.cpp")

set(SOURCES
    "${BENCH_RUNNER}"
    "${FSRC}/apps/deepsystem/agent.hpp"
    "${FSRC}/apps/deepsystem/desktop.hpp"
    "${FSRC}/apps/deepsystem/agent.cpp"
    "${FSRC}/apps/deepsystem/coreai.cpp"
    "${FSRC}/src/session/client.cpp"
    "${FSRC}/src/system/sys_files.cpp"
)
if(EXISTS "${FSRC}/apps/deepsystem/harness.hpp")
    list(APPEND SOURCES "${FSRC}/apps/deepsystem/harness.hpp")
endif()
if(EXISTS "${FSRC}/apps/deepsystem/harness.cpp")
    list(APPEND SOURCES "${FSRC}/apps/deepsystem/harness.cpp")
endif()

add_executable(bench_runner ${SOURCES})
target_include_directories(bench_runner PRIVATE
    "${FSRC}/apps/deepsystem"
    "${FSRC}/src"
)
target_link_libraries(bench_runner PRIVATE Qt6::Network Qt6::Widgets)
