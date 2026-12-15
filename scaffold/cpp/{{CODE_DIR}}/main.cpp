// {{PROJECT_NAME}}: entry point.

#include <cstdio>

#ifndef APP_BUILD_TYPE
#define APP_BUILD_TYPE "unknown"
#endif

int main()
{
    std::printf("{{TARGET}}: %s build\n", APP_BUILD_TYPE);
    return 0;
}
