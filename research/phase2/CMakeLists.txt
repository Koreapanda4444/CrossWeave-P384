find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
add_executable(phase2_worker worker.c)
target_include_directories(phase2_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase2_worker PRIVATE crossweave cw_options)
add_custom_target(phase2-model-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_model.py $<TARGET_FILE:phase2_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/model-check.json
  DEPENDS phase2_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase2_model COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_model.py
    $<TARGET_FILE:phase2_worker> --output ${CMAKE_CURRENT_BINARY_DIR}/model-check.json)
  set_tests_properties(phase2_model PROPERTIES LABELS phase2 TIMEOUT 240)
endif()
add_custom_target(phase2-local-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_local.py
    --output ${CMAKE_CURRENT_BINARY_DIR}/local-check.json VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase2_local COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_local.py
    --output ${CMAKE_CURRENT_BINARY_DIR}/local-check.json)
  set_tests_properties(phase2_local PROPERTIES LABELS phase2 TIMEOUT 240)
endif()
add_custom_target(phase2-paired-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_pairs.py $<TARGET_FILE:phase2_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/paired-check.json
  DEPENDS phase2_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase2_paired COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_pairs.py
    $<TARGET_FILE:phase2_worker> --output ${CMAKE_CURRENT_BINARY_DIR}/paired-check.json)
  set_tests_properties(phase2_paired PROPERTIES LABELS phase2 TIMEOUT 90)
endif()
