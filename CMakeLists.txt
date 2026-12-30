cmake_minimum_required(VERSION 3.24)
project(GameGenerationTest LANGUAGES NONE)

set(bin "${CMAKE_CURRENT_SOURCE_DIR}/.venv/bin")

set(rlc_DIR "${CMAKE_CURRENT_SOURCE_DIR}/.venv/share/rlc/cmake")
find_package(rlc CONFIG REQUIRED PATHS "${rlc_DIR}" NO_DEFAULT_PATH)
set(src "${CMAKE_CURRENT_SOURCE_DIR}/src")
set(FUZZ_RUNS 10000 CACHE STRING "Inputs per fuzz mode")
set(FUZZ_SEED 42 CACHE STRING "libFuzzer seed")
set(FUZZ_MAX_LEN 1024 CACHE STRING "Maximum input size in bytes")
set(TRAIN_STEPS 8192 CACHE STRING "Decisions per training run")
enable_testing()

rlc(game SHARED INPUT src/game.rl OUTPUT libgame.so INCLUDES src)
add_custom_target(simulation ALL DEPENDS game)

# The website has its own copy of the types in tools/site.
foreach(name IN ITEMS rules scoring drivers bots)
  rlc_add_test(${name} INPUT tests/${name}.rl INCLUDES src tests tools/site)
endforeach()
add_custom_target(check COMMAND "${CMAKE_CTEST_COMMAND}" -R "^(rules|bots|scoring)$" --output-on-failure
  DEPENDS rules bots scoring USES_TERMINAL VERBATIM)
add_custom_target(check-scores COMMAND "${CMAKE_CTEST_COMMAND}" -R "^scoring$" --output-on-failure
  DEPENDS scoring USES_TERMINAL)

function(fuzz_mode name input)
  rlc_add_fuzzer(${name} INPUT tests/${input}.rl INCLUDES src tests
    RUNS ${FUZZ_RUNS} SEED ${FUZZ_SEED} MAX_LEN ${FUZZ_MAX_LEN})
endfunction()

add_custom_target(check-drivers
  COMMAND "${CMAKE_CTEST_COMMAND}" -R "^drivers$" --output-on-failure
  DEPENDS drivers USES_TERMINAL)
fuzz_mode(fuzz-raw fuzz)
fuzz_mode(fuzz-setup fuzz_setup)
add_dependencies(fuzz-setup check-drivers)
fuzz_mode(fuzz-legal fuzz_legal)
fuzz_mode(fuzz-audit fuzz_audit)
add_custom_target(fuzz DEPENDS fuzz-raw fuzz-legal fuzz-audit)
foreach(mode IN ITEMS raw legal audit)
  add_dependencies(fuzz-${mode} check-drivers)
endforeach()

# The Python tools also launch rlc as a subprocess.
set(tools "${CMAKE_COMMAND}" -E env "PATH=${bin}:$ENV{PATH}" "OMP_NUM_THREADS=1")
# desk.rl adds the bots to the interface. Pictures come from images/, as on the website.
rlc_add_pygame(desk INPUT tools/desk.rl INCLUDES src)
set(show ${tools} rlc-pygame desk-pygame/wrapper.py --ui desk-pygame/ui.py
  --assets "${CMAKE_CURRENT_SOURCE_DIR}/images" --move-every 0)
add_custom_target(play COMMAND ${show} DEPENDS desk-files USES_TERMINAL VERBATIM)
set(BOT warlord CACHE STRING "The bot that play-bot plays against")
add_custom_target(play-bot COMMAND ${show} --player "1=rl:bot_${BOT}" DEPENDS desk-files USES_TERMINAL VERBATIM)
add_custom_target(preview
  COMMAND ${CMAKE_COMMAND} -E env SDL_VIDEODRIVER=dummy ${show} --frames 2
    --screenshot "${CMAKE_CURRENT_BINARY_DIR}/preview.png"
  DEPENDS desk-files VERBATIM)
add_custom_target(zip COMMAND "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/tools/site.py" zip VERBATIM)
add_custom_target(train
  DEPENDS check-scores
  COMMAND ${tools} bash -o pipefail -c "rlc-learn \"$@\" 2>&1 | tee train.log" train "${src}/training.rl" -i "${src}"
    --no-tensorboard --envs 8 --steps-per-env 64 --total-steps ${TRAIN_STEPS} -o agent.pt
  USES_TERMINAL VERBATIM)
add_custom_target(evaluate
  COMMAND ${tools} rlc-play "${src}/training.rl" agent.pt -i "${src}"
    --iterations 5 --print-scores -o games.log
  COMMAND "${CMAKE_COMMAND}" -E cat games.log
  USES_TERMINAL VERBATIM)

add_custom_target(examples-check)
foreach(entry IN ITEMS skirmish/src/full_game blackjack/black_jack battleship/board
                       tic_tac_toe/tic_tac_toe_ui space_hulk/ui)
  set(file "${CMAKE_CURRENT_SOURCE_DIR}/examples/${entry}.rl")
  get_filename_component(dir "${file}" DIRECTORY)
  add_custom_command(TARGET examples-check POST_BUILD
    COMMAND rlc::rlc "${file}" -i "${dir}" --type-checked -o "${CMAKE_CURRENT_BINARY_DIR}/example.mlir"
    VERBATIM)
endforeach()

add_custom_target(clicks
  COMMAND bash "${CMAKE_CURRENT_SOURCE_DIR}/web/build.sh" "${CMAKE_CURRENT_BINARY_DIR}/web"
  COMMAND node "${CMAKE_CURRENT_SOURCE_DIR}/tests/browser.js"
  VERBATIM)

add_custom_target(web
  COMMAND bash "${CMAKE_CURRENT_SOURCE_DIR}/web/build.sh" "${CMAKE_CURRENT_BINARY_DIR}/web"
  VERBATIM)
add_custom_target(serve
  COMMAND "${bin}/python" -m http.server 8000 --bind 127.0.0.1 --directory "${CMAKE_CURRENT_BINARY_DIR}/web"
  DEPENDS web USES_TERMINAL VERBATIM)

add_custom_target(fuzz-report
  COMMAND ${tools} "${bin}/python" tools/fuzz_report.py "${CMAKE_CURRENT_BINARY_DIR}"
    "${FUZZ_RUNS}" "${FUZZ_SEED}" "${FUZZ_MAX_LEN}" "${RLC_CLANG}"
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
  DEPENDS check-drivers USES_TERMINAL VERBATIM)

add_custom_target(hotseat
  COMMAND ${tools} "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/examples/hotseat/play.py"
  USES_TERMINAL VERBATIM)
add_custom_target(check-privacy
  COMMAND ${tools} SDL_VIDEODRIVER=dummy "${bin}/python" "${CMAKE_CURRENT_SOURCE_DIR}/examples/hotseat/play.py" --check
  VERBATIM)
add_dependencies(examples-check check-privacy)

# Every picture of the game, drawn again from nothing: see "Make the pictures" in README.md. Each step leaves a stamp in
# build/images, so a second run only repeats the steps whose inputs changed. The results go to docs, images and src.
set(root "${CMAKE_CURRENT_SOURCE_DIR}")
set(stamps "${CMAKE_CURRENT_BINARY_DIR}/images")
set(map_env "${CMAKE_CURRENT_BINARY_DIR}/map-env")
set(map_data "${CMAKE_CURRENT_BINARY_DIR}/map-data")      # downloaded map data and fonts
set(map_python "${map_env}/bin/python")
set(maps "${root}/docs/map")
set(cards "${root}/docs/cards")
function(picture_step name)
  cmake_parse_arguments(PARSE_ARGV 1 step "" "COMMENT" "RUN;DEPENDS;AFTER")
  list(TRANSFORM step_AFTER REPLACE "(.+)" "${stamps}/\\1.stamp")
  add_custom_command(OUTPUT "${stamps}/${name}.stamp"
    COMMAND ${step_RUN}
    COMMAND "${CMAKE_COMMAND}" -E make_directory "${stamps}"
    COMMAND "${CMAKE_COMMAND}" -E touch "${stamps}/${name}.stamp"
    DEPENDS ${step_DEPENDS} ${step_AFTER} WORKING_DIRECTORY "${root}" COMMENT "${step_COMMENT}" VERBATIM)
endfunction()

picture_step(env COMMENT "Installing what the drawing scripts need" DEPENDS "${maps}/requirements.txt"
  RUN "${bin}/python" -m venv "${map_env}"
  COMMAND "${map_python}" -m pip install -q --disable-pip-version-check -r "${maps}/requirements.txt")
set(map_inputs "${maps}/make_map.py" "${maps}/lines.json" "${maps}/places.csv" "${maps}/peoples.csv")
picture_step(map COMMENT "Drawing the reference map" AFTER env DEPENDS ${map_inputs}
  RUN "${map_python}" docs/map/make_map.py "${map_data}")

# The board with regions, the painting, the board with hexes, and the candidates
set(illustrated)
foreach(look IN ITEMS "scroll silk regions" "scroll silk" "scroll silk hex" "scroll plain" ink stone mist gold)
  string(REPLACE " " "-" name "map-${look}")
  string(REPLACE " " ";" look_args "${look}")
  picture_step(${name} COMMENT "Drawing the painted map: ${look}" AFTER map
    DEPENDS ${map_inputs} "${maps}/make_illustrated_map.py" "${maps}/styles.py" "${maps}/hexes.py" "${maps}/regions.py"
      "${maps}/regions.csv" "${maps}/sources.csv" "${maps}/sources_intro.md"
    RUN "${map_python}" docs/map/make_illustrated_map.py "${map_data}" ${look_args})
  list(APPEND illustrated "${stamps}/${name}.stamp")
endforeach()

picture_step(cards COMMENT "Drawing the cards, the discs and the cover" AFTER map-scroll-silk-regions
  DEPENDS "${cards}/make_cards.py" "${cards}/figures.py" "${cards}/cover.py" "${cards}/cards.csv" "${cards}/orders.csv"
  RUN "${map_python}" docs/cards/make_cards.py "${map_data}")
picture_step(data COMMENT "Writing what the rules read from the maps and the cards" AFTER map-scroll-silk-regions
  DEPENDS "${root}/tools/make_board.py" "${root}/tools/make_cards.py" "${root}/tools/make_orders.py"
    "${cards}/cards.csv" "${cards}/orders.csv" "${cards}/decks.csv"
  RUN "${map_python}" tools/make_board.py
  COMMAND "${map_python}" tools/make_cards.py
  COMMAND "${map_python}" tools/make_orders.py)
# The fonts of the screen, from the packages that the map script downloaded. Their licences lie next to them.
set(marcellus package/400Regular/Marcellus_400Regular.ttf)
set(alegreya package/500Medium/Alegreya_500Medium.ttf)
picture_step(fonts COMMENT "Unpacking the fonts of the screen" AFTER map-scroll-silk-regions
  RUN "${CMAKE_COMMAND}" -E chdir "${map_data}" "${CMAKE_COMMAND}" -E tar xzf marcellus.tgz -- ${marcellus}
  COMMAND "${CMAKE_COMMAND}" -E chdir "${map_data}" "${CMAKE_COMMAND}" -E tar xzf alegreya.tgz -- ${alegreya}
  COMMAND "${CMAKE_COMMAND}" -E copy "${map_data}/${marcellus}" "${root}/images/fonts/marcellus.ttf"
  COMMAND "${CMAKE_COMMAND}" -E copy "${map_data}/${alegreya}" "${root}/images/fonts/alegreya.ttf")
picture_step(pictures COMMENT "Turning the drawings into the pictures of the game" AFTER map-scroll-silk-regions cards data
  DEPENDS "${root}/tools/make_images.js" RUN node tools/make_images.js)
add_custom_target(images DEPENDS ${illustrated} "${stamps}/fonts.stamp" "${stamps}/pictures.stamp")
