cmake_minimum_required(VERSION 3.21)

project(
    SexLabAdapter
    VERSION 0.1.0
    DESCRIPTION "SexLab API for OStim users"
    LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

set(BUILD_TESTS OFF CACHE BOOL "" FORCE)
add_subdirectory(extern/CommonLibSSE-NG CommonLibSSE EXCLUDE_FROM_ALL)
include(extern/CommonLibSSE-NG/cmake/CommonLibSSE.cmake)

set(MOD_FOLDER "C:/Steam/steamapps/common/Skyrim Special Edition/ModOrganizer Data/mods/SexLab Adapter" CACHE PATH "Mod folder the built DLL and translation.json are copied to")
set(TRANSLATION_FILE "${CMAKE_CURRENT_SOURCE_DIR}/data/SKSE/Plugins/SexLabAdapter/translation.json")
set(SETTINGS_FILE "${CMAKE_CURRENT_SOURCE_DIR}/data/SKSE/Plugins/SexLabAdapter/settings.json")

file(GLOB_RECURSE sources CONFIGURE_DEPENDS src/*.cpp src/*.h)

add_commonlibsse_plugin(
    SexLabUtil
    NAME "SexLabUtil"
    VERSION 0.0.0.1
    USE_ADDRESS_LIBRARY
    SOURCES ${sources})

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
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${MOD_FOLDER}/SKSE/Plugins/SexLabAdapter"
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different "$<TARGET_FILE:SexLabUtil>" "${MOD_FOLDER}/SKSE/Plugins/$<TARGET_FILE_NAME:SexLabUtil>"
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different "${TRANSLATION_FILE}" "${MOD_FOLDER}/SKSE/Plugins/SexLabAdapter/translation.json"
    COMMAND "${CMAKE_COMMAND}" -E copy_if_different "${SETTINGS_FILE}" "${MOD_FOLDER}/SKSE/Plugins/SexLabAdapter/settings.json"
    VERBATIM)
