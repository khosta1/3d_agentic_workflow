# glad: the OpenGL 4.6 core function loader

Generated, not written: do not edit. Made once by the baseline's cpp-glfw
module with glad 2.0.8 (`pip install glad2==2.0.8`, in a throwaway venv):

    glad --reproducible --api "gl:core=4.6" --extensions "" --out-path . c

No extensions: add the ones a project needs by regenerating with
`--extensions GL_KHR_debug,...` (or at https://glad.dav1d.de, same settings).
License: the generated files are (WTFPL OR CC0-1.0) AND Apache-2.0
(Khronos specification), as their header says.
