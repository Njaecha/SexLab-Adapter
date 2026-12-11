cmake_minimum_required(VERSION 3.21)

project(
    FrameworkUnifier
    VERSION 0.1.0
    DESCRIPTION "Framework Unifier - framework API adapters"
    LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(BUILD_TESTS OFF CACHE BOOL "" FORCE)
add_subdirectory(extern/CommonLibSSE-NG CommonLibSSE EXCLUDE_FROM_ALL)
include(extern/CommonLibSSE-NG/cmake/CommonLibSSE.cmake)

set(OUTPUT_FOLDER "C:/Steam/steamapps/common/Skyrim Special Edition/ModOrganizer Data/mods/Framework Unifier"
    CACHE PATH "MO2 mod folder the build deploys into")

file(GLOB_RECURSE sexlab_sources CONFIGURE_DEPENDS src/common/*.cpp src/common/*.h src/sexlab/*.cpp src/sexlab/*.h)

add_commonlibsse_plugin(
    SexLabUtil
    NAME "SexLabUtil"
    AUTHOR "Framework Unifier"
    VERSION 0.0.0.1
    USE_ADDRESS_LIBRARY
    SOURCES ${sexlab_sources})

target_include_directories(SexLabUtil PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/src
    ${CMAKE_CURRENT_SOURCE_DIR}/extern/OStim)
target_compile_features(SexLabUtil PRIVATE cxx_std_23)
target_compile_definitions(SexLabUtil PRIVATE _ITERATOR_DEBUG_LEVEL=0 $<$<CONFIG:Release,RelWithDebInfo>:NDEBUG>)
target_compile_options(SexLabUtil PRIVATE /Zc:preprocessor /Zc:enumTypes /Zc:templateScope /utf-8 /external:W0 /bigobj)
target_precompile_headers(SexLabUtil PRIVATE src/common/PCH.h)

add_custom_command(
    TARGET SexLabUtil
    POST_BUILD
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${OUTPUT_FOLDER}/SKSE/Plugins"
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different "$<TARGET_FILE:SexLabUtil>" "${OUTPUT_FOLDER}/SKSE/Plugins/$<TARGET_FILE_NAME:SexLabUtil>"
    VERBATIM)
