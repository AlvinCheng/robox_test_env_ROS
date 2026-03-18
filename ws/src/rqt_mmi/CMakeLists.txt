cmake_minimum_required(VERSION 2.8.3)
project(rqt_mmi)
# Load catkin and all dependencies required for this package
find_package(catkin REQUIRED)
catkin_package()
catkin_python_setup()

set(RQT_MMI_LIBS_DIR ${CMAKE_CURRENT_SOURCE_DIR}/scripts)
set(RQT_MMI_LIBS "${RQT_MMI_LIBS_DIR}/libidc.so;${RQT_MMI_LIBS_DIR}/libidc.a")
catkin_package(
    LIBRARIES rqt_mmi_libs
)
add_library(rqt_mmi_libs
SHARED ${RQT_MMI_LIBS}
)
add_custom_command( TARGET rqt_mmi_libs POST_BUILD COMMAND cp ${RQT_MMI_LIBS} ${CMAKE_LIBRARY_OUTPUT_DIRECTORY}/ )
set_target_properties(rqt_mmi_libs PROPERTIES LINKER_LANGUAGE CXX )
install(FILES ${RQT_MMI_LIBS}
  DESTINATION ${CATKIN_PACKAGE_LIB_DESTINATION}
)



install(PROGRAMS rqt_mmi
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

