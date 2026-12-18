find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
add_executable(permutation_worker ${PROJECT_SOURCE_DIR}/research/structural/worker.c)
target_include_directories(permutation_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(permutation_worker PRIVATE crossweave cw_options)
add_custom_target(exact_model-check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_bitvectors.py $<TARGET_FILE:permutation_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/model-check.json
  DEPENDS permutation_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME exact_model COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_bitvectors.py
    $<TARGET_FILE:permutation_worker> --output ${CMAKE_CURRENT_BINARY_DIR}/model-check.json)
  set_tests_properties(exact_model PROPERTIES LABELS exact TIMEOUT 240)
endif()
add_custom_target(exact_local-check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_local_identities.py
    --output ${CMAKE_CURRENT_BINARY_DIR}/local-check.json VERBATIM)
if(BUILD_TESTING)
  add_test(NAME exact_local COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_local_identities.py
    --output ${CMAKE_CURRENT_BINARY_DIR}/local-check.json)
  set_tests_properties(exact_local PROPERTIES LABELS exact TIMEOUT 240)
endif()
add_custom_target(exact_paired-check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_paired_queries.py $<TARGET_FILE:permutation_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/paired-check.json
  DEPENDS permutation_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME exact_paired COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_paired_queries.py
    $<TARGET_FILE:permutation_worker> --output ${CMAKE_CURRENT_BINARY_DIR}/paired-check.json)
  set_tests_properties(exact_paired PROPERTIES LABELS exact TIMEOUT 90)
endif()
add_custom_target(exact_certify-p2
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/research/structural/certify_p2.py $<TARGET_FILE:permutation_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/p2-certificate.json
  DEPENDS permutation_worker VERBATIM)
add_custom_target(research-exact-smoke
  DEPENDS exact_model-check exact_local-check exact_paired-check exact_certify-p2)
if(BUILD_TESTING)
  add_test(NAME exact_p2_certificate COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/research/structural/certify_p2.py
    $<TARGET_FILE:permutation_worker> --output ${CMAKE_CURRENT_BINARY_DIR}/p2-certificate.json)
  set_tests_properties(exact_p2_certificate PROPERTIES LABELS exact TIMEOUT 120)
endif()
add_executable(campaign_worker ${PROJECT_SOURCE_DIR}/research/differential/campaign_worker.c)
target_include_directories(campaign_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(campaign_worker PRIVATE crossweave cw_options)
add_custom_target(exact_campaign-check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_permutation_campaign.py $<TARGET_FILE:campaign_worker>
  DEPENDS campaign_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME exact_campaign COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_permutation_campaign.py $<TARGET_FILE:campaign_worker>)
  set_tests_properties(exact_campaign PROPERTIES LABELS exact TIMEOUT 60)
endif()
add_executable(analysis_worker ${PROJECT_SOURCE_DIR}/research/common/analysis_worker.c)
target_include_directories(analysis_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(analysis_worker PRIVATE crossweave cw_options)
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  add_executable(scalar_timing ${PROJECT_SOURCE_DIR}/research/performance/timing.c)
  target_include_directories(scalar_timing PRIVATE ${PROJECT_SOURCE_DIR}/include)
  target_link_libraries(scalar_timing PRIVATE crossweave cw_options m)
endif()
if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
  add_executable(profile_costs ${PROJECT_SOURCE_DIR}/research/performance/profile_costs.c)
  target_include_directories(profile_costs PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(profile_costs PRIVATE crossweave cw_options)
  target_link_options(profile_costs PRIVATE
    -Wl,--wrap=cw_permute -Wl,--wrap=cw_clean -Wl,--wrap=cw_alloc
    -Wl,--wrap=cw_free -Wl,--wrap=cw_validate_aead)
endif()
option(CRYPTO_BUILD_SCALAR_CANDIDATE "Build frozen research-only scalar candidate for validation" OFF)
if(CRYPTO_BUILD_SCALAR_CANDIDATE)
  get_target_property(candidate_sources crossweave SOURCES)
  list(REMOVE_ITEM candidate_sources src/crossweave_p384.c)
  list(TRANSFORM candidate_sources PREPEND "${PROJECT_SOURCE_DIR}/")
  add_library(scalar_candidate STATIC ${candidate_sources} ${PROJECT_SOURCE_DIR}/research/performance/scalar_candidate.c)
  target_include_directories(scalar_candidate PUBLIC ${PROJECT_SOURCE_DIR}/include PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(scalar_candidate PRIVATE cw_options OpenSSL::Crypto)
  add_executable(scalar_candidate_worker ${PROJECT_SOURCE_DIR}/research/structural/worker.c)
  target_include_directories(scalar_candidate_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(scalar_candidate_worker PRIVATE scalar_candidate cw_options)
  add_executable(scalar_candidate_contracts ${PROJECT_SOURCE_DIR}/tests/argument_contracts.c)
  target_include_directories(scalar_candidate_contracts PRIVATE ${PROJECT_SOURCE_DIR}/src ${PROJECT_SOURCE_DIR}/tests)
  target_link_libraries(scalar_candidate_contracts PRIVATE scalar_candidate cw_options)
  add_executable(scalar_candidate_benchmark ${PROJECT_SOURCE_DIR}/bench/benchmark.c ${PROJECT_SOURCE_DIR}/bench/baselines.c)
  target_include_directories(scalar_candidate_benchmark PRIVATE ${PROJECT_SOURCE_DIR}/tests ${PROJECT_SOURCE_DIR}/bench)
  target_link_libraries(scalar_candidate_benchmark PRIVATE scalar_candidate cw_options OpenSSL::Crypto)
  if(NOT WIN32)
    target_compile_definitions(scalar_candidate_benchmark PRIVATE _POSIX_C_SOURCE=200809L)
  endif()
endif()
execute_process(COMMAND ${Python3_EXECUTABLE} -c "import z3"
  RESULT_VARIABLE exact_solver_missing OUTPUT_QUIET ERROR_QUIET)
if(exact_solver_missing)
  message(FATAL_ERROR "Exact research requires Z3: python -m pip install -r research/requirements.txt")
endif()
add_custom_target(exact_integrated-check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_permutation_integration.py --build-dir ${PROJECT_BINARY_DIR}
  DEPENDS permutation_worker campaign_worker analysis_worker VERBATIM)
add_dependencies(research-exact-smoke exact_campaign-check exact_integrated-check)
add_custom_target(research-exact-full
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/research/experiments/permutation_suite.py --suite full
    --build-dir ${PROJECT_BINARY_DIR} --config $<CONFIG>
    --manifest ${PROJECT_SOURCE_DIR}/research/experiments/registrations/transcript/default_manifest.json
    --output ${PROJECT_BINARY_DIR}/research-exact-full
  DEPENDS permutation_worker campaign_worker analysis_worker VERBATIM)
if(BUILD_TESTING)
  add_test(NAME exact_integrated COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/tests/research/test_permutation_integration.py --build-dir ${PROJECT_BINARY_DIR})
  set_tests_properties(exact_integrated PROPERTIES LABELS exact TIMEOUT 120)
endif()
add_custom_target(research-exact-archive-check
  COMMAND ${Python3_EXECUTABLE} ${PROJECT_SOURCE_DIR}/research/evidence/replay_permutation.py
    --build-dir ${PROJECT_BINARY_DIR}
  DEPENDS permutation_worker VERBATIM)
add_dependencies(research-exact-smoke research-exact-archive-check)
