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
add_custom_target(phase2-certify-p2
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/certify_p2.py $<TARGET_FILE:phase2_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/p2-certificate.json
  DEPENDS phase2_worker VERBATIM)
add_custom_target(phase2-smoke
  DEPENDS phase2-model-check phase2-local-check phase2-paired-check phase2-certify-p2)
if(BUILD_TESTING)
  add_test(NAME phase2_p2_certificate COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/certify_p2.py
    $<TARGET_FILE:phase2_worker> --output ${CMAKE_CURRENT_BINARY_DIR}/p2-certificate.json)
  set_tests_properties(phase2_p2_certificate PROPERTIES LABELS phase2 TIMEOUT 120)
endif()
add_executable(phase2_campaign_worker campaign_worker.c)
target_include_directories(phase2_campaign_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase2_campaign_worker PRIVATE crossweave cw_options)
add_custom_target(phase2-campaign-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_campaign.py $<TARGET_FILE:phase2_campaign_worker>
  DEPENDS phase2_campaign_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase2_campaign COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_campaign.py $<TARGET_FILE:phase2_campaign_worker>)
  set_tests_properties(phase2_campaign PROPERTIES LABELS phase2 TIMEOUT 60)
endif()
add_executable(phase2_analysis_worker analysis_worker.c)
target_include_directories(phase2_analysis_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase2_analysis_worker PRIVATE crossweave cw_options)
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  add_executable(phase2_timing timing.c)
  target_include_directories(phase2_timing PRIVATE ${PROJECT_SOURCE_DIR}/include)
  target_link_libraries(phase2_timing PRIVATE crossweave cw_options m)
endif()
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  add_executable(phase2_profile profile_costs.c)
  target_include_directories(phase2_profile PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(phase2_profile PRIVATE crossweave cw_options)
  target_link_options(phase2_profile PRIVATE
    -Wl,--wrap=cw_permute -Wl,--wrap=cw_clean -Wl,--wrap=cw_alloc
    -Wl,--wrap=cw_free -Wl,--wrap=cw_validate_aead)
endif()
