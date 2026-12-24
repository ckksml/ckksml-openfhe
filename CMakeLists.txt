# Builds the openfhe-python extension module against the OpenFHE installation made by ci/build_openfhe.sh, and
# installs it as ckksml_openfhe/openfhe.<ext>. The sources are those of openfhe-python at OPENFHE_PYTHON_TAG
# (versions.env); only the package name differs, so the module loads as ckksml_openfhe.openfhe.
cmake_minimum_required(VERSION 3.16.3)
project(ckksml_openfhe LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(APPLE)
    set(CMAKE_CXX_VISIBILITY_PRESET default)
endif()

file(STRINGS "${CMAKE_CURRENT_SOURCE_DIR}/versions.env" _pins REGEX "^OPENFHE_")
foreach(_line IN LISTS _pins)
    string(REGEX MATCH "^([A-Z_]+)=(.*)$" _ "${_line}")
    set(${CMAKE_MATCH_1} "${CMAKE_MATCH_2}")
endforeach()
string(REGEX REPLACE "^v" "" OPENFHE_PYTHON_VERSION "${OPENFHE_PYTHON_TAG}")
string(REGEX REPLACE "^v" "" OPENFHE_VERSION "${OPENFHE_DEVELOPMENT_TAG}")

set(OPENFHE_PYTHON_SRC "${CMAKE_CURRENT_SOURCE_DIR}/build-src/openfhe-python" CACHE PATH
    "openfhe-python sources (fetched by ci/build_openfhe.sh)")
if(NOT EXISTS "${OPENFHE_PYTHON_SRC}/src/lib/bindings.cpp")
    message(FATAL_ERROR "openfhe-python sources not found in ${OPENFHE_PYTHON_SRC}: run ci/build_openfhe.sh first")
endif()

find_package(OpenFHE ${OPENFHE_VERSION} REQUIRED)
message(STATUS "OpenFHE ${OpenFHE_VERSION} from ${OpenFHE_LIBDIR}")

find_package(Python 3.12 REQUIRED COMPONENTS Interpreter Development.Module)
set(PYBIND11_FINDPYTHON ON)
# pybind11 2.12 is the first release with the numpy 2 ABI (see openfhe-python's CMakeLists.txt)
find_package(pybind11 2.12 CONFIG REQUIRED)
set(CMAKE_INTERPROCEDURAL_OPTIMIZATION OFF)

file(GLOB_RECURSE OPENFHE_PY_SOURCES CONFIGURE_DEPENDS "${OPENFHE_PYTHON_SRC}/src/lib/*.cpp")
set(OPENFHE_PY_INCLUDE "${OPENFHE_PYTHON_SRC}/src/include")

# Same include directories, libraries and flags as openfhe-python's own CMakeLists.txt
include_directories(${OPENMP_INCLUDES} ${OpenFHE_INCLUDE} ${OpenFHE_INCLUDE}/third-party/include
                    ${OpenFHE_INCLUDE}/core ${OpenFHE_INCLUDE}/pke ${OpenFHE_INCLUDE}/binfhe
                    ${OPENFHE_PY_INCLUDE}/pke ${OPENFHE_PY_INCLUDE}/binfhe ${OPENFHE_PY_INCLUDE}/docstrings
                    ${OPENFHE_PY_INCLUDE})
link_directories(${OpenFHE_LIBDIR} ${OPENMP_LIBRARIES})
link_libraries(${OpenFHE_SHARED_LIBRARIES})

pybind11_add_module(openfhe ${OPENFHE_PY_SOURCES})
target_compile_definitions(openfhe PRIVATE OPENFHE_PYTHON_VERSION_STR="${OPENFHE_PYTHON_VERSION}")
# Absolute paths to the OpenFHE libraries at build time; auditwheel and delocate copy them into the wheel
# and rewrite the paths.
set_target_properties(openfhe PROPERTIES BUILD_RPATH "${OpenFHE_LIBDIR}" INSTALL_RPATH "${OpenFHE_LIBDIR}")

install(TARGETS openfhe LIBRARY DESTINATION ckksml_openfhe)
