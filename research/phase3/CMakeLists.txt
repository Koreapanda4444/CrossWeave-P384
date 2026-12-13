find_package(Python3 3.11 REQUIRED COMPONENTS Interpreter)
execute_process(COMMAND ${Python3_EXECUTABLE} -c "import z3; import pysat"
  RESULT_VARIABLE phase3_missing OUTPUT_QUIET ERROR_QUIET)
if(phase3_missing)
  message(FATAL_ERROR "Optional phase3 dependencies: python -m pip install -r research/phase3/requirements.txt")
endif()
add_executable(phase3_worker ../phase2/worker.c)
target_include_directories(phase3_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_worker PRIVATE crossweave cw_options)
add_executable(phase3_aead_runner ${PROJECT_SOURCE_DIR}/tests/aead_runner.c)
target_include_directories(phase3_aead_runner PRIVATE ${PROJECT_SOURCE_DIR}/tests)
target_link_libraries(phase3_aead_runner PRIVATE crossweave cw_options)
add_executable(phase3_diff_worker ../phase2/campaign_worker.c)
target_include_directories(phase3_diff_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_diff_worker PRIVATE crossweave cw_options)
add_executable(phase3_joint_worker joint_worker.c)
target_include_directories(phase3_joint_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_joint_worker PRIVATE crossweave cw_options)
add_executable(phase3_transition_worker transition_worker.c)
target_include_directories(phase3_transition_worker PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_transition_worker PRIVATE crossweave cw_options)
add_executable(phase3_costs costs.c)
target_include_directories(phase3_costs PRIVATE ${PROJECT_SOURCE_DIR}/src)
target_link_libraries(phase3_costs PRIVATE crossweave cw_options)
if(NOT WIN32)
  target_compile_definitions(phase3_costs PRIVATE _POSIX_C_SOURCE=200809L)
endif()
add_custom_target(phase3-smoke
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_suite.py --suite smoke
    --worker $<TARGET_FILE:phase3_worker> --transition-worker $<TARGET_FILE:phase3_transition_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/smoke.json
  DEPENDS phase3_worker phase3_transition_worker phase3_aead_runner VERBATIM)
if(BUILD_TESTING)
  add_test(NAME phase3_execution COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_execution.py)
  set_tests_properties(phase3_execution PROPERTIES LABELS phase3 TIMEOUT 30)
endif()
add_custom_target(phase3-dag-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_dag.py $<TARGET_FILE:phase3_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/dag-validation.json
  DEPENDS phase3_worker VERBATIM)
add_custom_target(phase3-archive-check
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_suite.py --suite archive
    --worker $<TARGET_FILE:phase3_worker> --transition-worker $<TARGET_FILE:phase3_transition_worker>
    --output ${CMAKE_CURRENT_BINARY_DIR}/archive.json
  DEPENDS phase3_worker phase3_transition_worker VERBATIM)
add_custom_target(phase3-full
  COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/run.py --suite full
    --build-dir ${PROJECT_BINARY_DIR} --config $<CONFIG>
    --manifest ${CMAKE_CURRENT_SOURCE_DIR}/manifests/full.json --output ${PROJECT_BINARY_DIR}/phase3-full
  DEPENDS phase3_worker phase3_diff_worker phase3_joint_worker phase3_transition_worker phase3_aead_runner VERBATIM)
if(BUILD_TESTING)
  foreach(suite structural mode repro selection archive)
    add_test(NAME phase3_${suite} COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/check_suite.py
      --suite ${suite} --worker $<TARGET_FILE:phase3_worker> --transition-worker $<TARGET_FILE:phase3_transition_worker>
      --output ${CMAKE_CURRENT_BINARY_DIR}/${suite}.json)
    set_tests_properties(phase3_${suite} PROPERTIES LABELS phase3 TIMEOUT 240)
  endforeach()
endif()

option(CRYPTO_BUILD_PHASE3_CANDIDATE "Build isolated fixed-round candidate and frozen scalar baseline" OFF)
if(CRYPTO_BUILD_PHASE3_CANDIDATE)
  get_target_property(phase3_common_sources crossweave SOURCES)
  list(REMOVE_ITEM phase3_common_sources src/crossweave_p384.c)
  list(TRANSFORM phase3_common_sources PREPEND "${PROJECT_SOURCE_DIR}/")
  foreach(variant baseline candidate)
    if(variant STREQUAL "baseline")
      set(phase3_permutation baseline_p384.c)
    else()
      set(phase3_permutation fixed_candidate.c)
    endif()
    add_library(phase3_${variant} STATIC ${phase3_common_sources} ${phase3_permutation})
    target_include_directories(phase3_${variant} PUBLIC ${PROJECT_SOURCE_DIR}/include PRIVATE ${PROJECT_SOURCE_DIR}/src)
    target_link_libraries(phase3_${variant} PRIVATE cw_options OpenSSL::Crypto)
    add_executable(phase3_${variant}_benchmark benchmark.c ${PROJECT_SOURCE_DIR}/bench/baselines.c)
    target_include_directories(phase3_${variant}_benchmark PRIVATE ${PROJECT_SOURCE_DIR}/bench ${PROJECT_SOURCE_DIR}/tests)
    target_link_libraries(phase3_${variant}_benchmark PRIVATE phase3_${variant} cw_options OpenSSL::Crypto)
    if(NOT WIN32)
      target_compile_definitions(phase3_${variant}_benchmark PRIVATE _POSIX_C_SOURCE=200809L)
    endif()
  endforeach()
  foreach(runner worker aead_runner vector_runner contracts)
    if(runner STREQUAL "worker")
      set(runner_sources ../phase2/worker.c)
    elseif(runner STREQUAL "aead_runner")
      set(runner_sources ${PROJECT_SOURCE_DIR}/tests/aead_runner.c)
    elseif(runner STREQUAL "contracts")
      set(runner_sources ${PROJECT_SOURCE_DIR}/tests/argument_contracts.c)
    else()
      set(runner_sources ${PROJECT_SOURCE_DIR}/tests/vector_runner.c ${PROJECT_SOURCE_DIR}/tests/permutation_test.c)
    endif()
    add_executable(phase3_candidate_${runner} ${runner_sources})
    target_include_directories(phase3_candidate_${runner} PRIVATE ${PROJECT_SOURCE_DIR}/src ${PROJECT_SOURCE_DIR}/tests)
    target_link_libraries(phase3_candidate_${runner} PRIVATE phase3_candidate cw_options)
  endforeach()
  if(CMAKE_SYSTEM_NAME STREQUAL "Linux")
    add_executable(phase3_candidate_timing timing.c)
    target_link_libraries(phase3_candidate_timing PRIVATE phase3_candidate cw_options m OpenSSL::Crypto)
    add_executable(phase3_candidate_profile ../phase2/profile_costs.c)
    target_include_directories(phase3_candidate_profile PRIVATE ${PROJECT_SOURCE_DIR}/src)
    target_link_libraries(phase3_candidate_profile PRIVATE phase3_candidate cw_options)
    target_link_options(phase3_candidate_profile PRIVATE -Wl,--wrap=cw_permute
      -Wl,--wrap=cw_clean -Wl,--wrap=cw_alloc -Wl,--wrap=cw_free -Wl,--wrap=cw_validate_aead)
  endif()
endif()
