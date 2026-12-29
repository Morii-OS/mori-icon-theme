cmake_minimum_required(VERSION 3.16)

project(Cutefish VERSION 1.0 LANGUAGES NONE)

if(DEFINED INSTALL_PREFIX AND NOT INSTALL_PREFIX STREQUAL "")
  set(CMAKE_INSTALL_PREFIX "${INSTALL_PREFIX}" CACHE PATH
      "Installation prefix" FORCE)
elseif(CMAKE_INSTALL_PREFIX_INITIALIZED_TO_DEFAULT)
  set(CMAKE_INSTALL_PREFIX "/usr" CACHE PATH
      "Installation prefix" FORCE)
endif()

set(CMAKE_INSTALL_LIBDIR "lib" CACHE PATH "Object code libraries")
include(GNUInstallDirs)

set(CUTEFISH_THEME_NAME "Cutefish")
set(CUTEFISH_ICON_INSTALL_DIR "${CMAKE_INSTALL_DATADIR}/icons")

configure_file(
  "${CMAKE_CURRENT_SOURCE_DIR}/cmake/install-theme.cmake.in"
  "${CMAKE_CURRENT_BINARY_DIR}/install-theme.cmake"
  @ONLY
)

install(SCRIPT "${CMAKE_CURRENT_BINARY_DIR}/install-theme.cmake")

# The pointer shapes are data, but data a desktop cannot use is worse than no
# data: an invisible cursor, or a click landing away from where it was aimed.
# So the committed set is checked, not only installed, and the check is a test
# rather than a step a job has to remember to run.
enable_testing()
find_program(PYTHON3_EXECUTABLE NAMES python3)
if(PYTHON3_EXECUTABLE)
  add_test(
    NAME cursors
    COMMAND "${PYTHON3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/check-cursors.py"
            "${CMAKE_CURRENT_SOURCE_DIR}/cursors"
  )
  # The same argument applies to the icons, with one more failure mode on top: a
  # theme that answers no name is a desktop where every application wears a
  # stranger's icon, and nothing on a running system ever says so. Two tests,
  # because they catch different things - one reads the committed files and asks
  # whether they are what a theme is allowed to ship, the other asks whether they
  # are still the files scripts/icons/ draws.
  add_test(
    NAME icons
    COMMAND "${PYTHON3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/check-icons.py"
            "${CMAKE_CURRENT_SOURCE_DIR}/src"
  )
  add_test(
    NAME icons-match-their-geometry
    COMMAND "${PYTHON3_EXECUTABLE}" "${CMAKE_CURRENT_SOURCE_DIR}/scripts/render-icons.py"
            --out "${CMAKE_CURRENT_SOURCE_DIR}/src" --check
  )
endif()
