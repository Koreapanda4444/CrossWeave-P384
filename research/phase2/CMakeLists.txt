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
option(CRYPTO_BUILD_SCALAR_CANDIDATE "Build frozen research-only scalar candidate for validation" OFF)
if(CRYPTO_BUILD_SCALAR_CANDIDATE)
  get_target_property(candidate_sources crossweave SOURCES)
  list(REMOVE_ITEM candidate_sources src/crossweave_p384.c)
  list(TRANSFORM candidate_sources PREPEND "${PROJECT_SOURCE_DIR}/")
  add_library(phase2_scalar_candidate STATIC ${candidate_sources} scalar_candidate.c)
  target_include_directories(phase2_scalar_candidate PUBLIC ${PROJECT_SOURCE_DIR}/include PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(phase2_scalar_candidate PRIVATE cw_options OpenSSL::Crypto)
  add_executable(phase2_candidate_worker worker.c)
  target_include_directories(phase2_candidate_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(phase2_candidate_worker PRIVATE phase2_scalar_candidate cw_options)
  add_executable(phase2_candidate_contracts ${PROJECT_SOURCE_DIR}/tests/argument_contracts.c)
  target_include_directories(phase2_candidate_contracts PRIVATE ${PROJECT_SOURCE_DIR}/src ${PROJECT_SOURCE_DIR}/tests)
  target_link_libraries(phase2_candidate_contracts PRIVATE phase2_scalar_candidate cw_options)
  add_executable(phase2_candidate_benchmark ${PROJECT_SOURCE_DIR}/bench/benchmark.c ${PROJECT_SOURCE_DIR}/bench/baselines.c)
  target_include_directories(phase2_candidate_benchmark PRIVATE ${PROJECT_SOURCE_DIR}/tests ${PROJECT_SOURCE_DIR}/bench)
  target_link_libraries(phase2_candidate_benchmark PRIVATE phase2_scalar_candidate cw_options OpenSSL::Crypto)
  if(NOT WIN32)
    target_compile_definitions(phase2_candidate_benchmark PRIVATE _POSIX_C_SOURCE=200809L)
  endif()
endif()
execute_process(COMMAND ${Python3_EXECUTABLE} -c "import z3"
  RESULT_VARIABLE phase2_solver_missing OUTPUT_QUIET ERROR_QUIET)
if(phase2_solver_missing)
  message(FATAL_ERROR "Optional phase2 research requires Z3: python -m pip install -r research/phase2/requirements.txt")
endif()
add_custom_target(phase2-integrated-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_integrated.py --build-dir ${PROJECT_BINARY_DIR}
  DEPENDS phase2_worker phase2_campaign_worker phase2_analysis_worker VERBATIM)
add_dependencies(phase2-smoke phase2-campaign-check phase2-integrated-check)
add_custom_target(phase2-full
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/run.py --suite full
    --build-dir ${PROJECT_BINARY_DIR} --config $<CONFIG>
    --manifest ${CMAKE_CURRENT_SOURCE_DIR}/default_manifest.json
    --output ${PROJECT_BINARY_DIR}/phase2-full
  DEPENDS phase2_worker phase2_campaign_worker phase2_analysis_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase2_integrated COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_integrated.py --build-dir ${PROJECT_BINARY_DIR})
  set_tests_properties(phase2_integrated PROPERTIES LABELS phase2 TIMEOUT 120)
endif()
add_custom_target(phase2-archive-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/replay_archive.py
    --build-dir ${PROJECT_BINARY_DIR} --results ${PROJECT_SOURCE_DIR}/research/results/phase2
  DEPENDS phase2_worker VERBATIM)
add_dependencies(phase2-smoke phase2-archive-check)
