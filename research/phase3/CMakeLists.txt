find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
execute_process(COMMAND ${Python3_EXECUTABLE} -c "import z3; import pysat"
  RESULT_VARIABLE phase3_missing OUTPUT_QUIET ERROR_QUIET)
if(phase3_missing)
  message(FATAL_ERROR "Optional phase3 dependencies: python -m pip install -r research/phase3/requirements.txt")
endif()
add_executable(phase3_worker ../phase2/worker.c)
target_include_directories(phase3_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_worker PRIVATE crossweave cw_options)
add_executable(phase3_diff_worker ../phase2/campaign_worker.c)
target_include_directories(phase3_diff_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_diff_worker PRIVATE crossweave cw_options)
add_executable(phase3_joint_worker joint_worker.c)
target_include_directories(phase3_joint_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_joint_worker PRIVATE crossweave cw_options)
add_executable(phase3_transition_worker transition_worker.c)
target_include_directories(phase3_transition_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_transition_worker PRIVATE crossweave cw_options)
add_custom_target(phase3-smoke
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_execution.py VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase3_execution COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_execution.py)
  set_tests_properties(phase3_execution PROPERTIES LABELS phase3 TIMEOUT 30)
endif()
add_custom_target(phase3-dag-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_dag.py $<TARGET_FILE:phase3_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/dag-validation.json
  DEPENDS phase3_worker VERBATIM)
add_dependencies(phase3-smoke phase3-dag-check)
