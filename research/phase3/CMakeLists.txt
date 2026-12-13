find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
execute_process(COMMAND ${Python3_EXECUTABLE} -c "import z3; import pysat"
  RESULT_VARIABLE phase3_missing OUTPUT_QUIET ERROR_QUIET)
if(phase3_missing)
  message(FATAL_ERROR "Optional phase3 dependencies: python -m pip install -r research/phase3/requirements.txt")
endif()
add_custom_target(phase3-smoke
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_execution.py VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase3_execution COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_execution.py)
  set_tests_properties(phase3_execution PROPERTIES LABELS phase3 TIMEOUT 30)
endif()
