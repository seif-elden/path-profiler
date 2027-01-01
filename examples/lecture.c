/* The timed example from the lecture (slides 29-34). It takes about 8 seconds. */
#include <stdio.h>
#include <unistd.h>

int cube(int x)
{
    sleep(2);               /* simulate longer computation */
    return x * x * x;
}

int square(int x)
{
    sleep(1);               /* simulate shorter computation */
    return x * x;
}

void f1(void)
{
    cube(2);
}

void f2(void)
{
    square(2);
    cube(4);
}

int main(void)
{
    f1();
    f2();
    cube(3);
    square(4);
    return 0;
}
