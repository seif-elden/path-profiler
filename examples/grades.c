/* Reads students and their marks, sorts them and prints a small report.
 * Input: the number of students, then one line each: id mark1 mark2 mark3 mark4
 */
#include <stdio.h>
#include <stdlib.h>

#define MARKS 4
#define MAX_STUDENTS 100000

struct student {
    int id;
    int marks[MARKS];
    double average;
};

struct student students[MAX_STUDENTS];

double average(const int *values, int n)
{
    int i, sum = 0;
    for (i = 0; i < n; i++)
        sum += values[i];
    return (double)sum / n;
}

char letter(double mark)
{
    if (mark >= 85) return 'A';
    if (mark >= 75) return 'B';
    if (mark >= 65) return 'C';
    if (mark >= 50) return 'D';
    return 'F';
}

void swap(struct student *a, struct student *b)
{
    struct student t = *a;
    *a = *b;
    *b = t;
}

int read_students(void)
{
    int n, i, j;
    if (scanf("%d", &n) != 1 || n < 1 || n > MAX_STUDENTS) {
        printf("bad input\n");
        exit(1);
    }
    for (i = 0; i < n; i++) {
        if (scanf("%d", &students[i].id) != 1) exit(1);
        for (j = 0; j < MARKS; j++)
            if (scanf("%d", &students[i].marks[j]) != 1) exit(1);
        students[i].average = average(students[i].marks, MARKS);
    }
    return n;
}

void sort_students(int n)           /* bubble sort, best average first */
{
    int i, j;
    for (i = 0; i < n - 1; i++)
        for (j = 0; j < n - 1 - i; j++)
            if (students[j].average < students[j + 1].average)
                swap(&students[j], &students[j + 1]);
}

void print_students(int n)
{
    int i;
    for (i = 0; i < n; i++)
        printf("%d %.2f %c\n", students[i].id, students[i].average,
               letter(students[i].average));
}

void print_summary(int n)
{
    int i, count[256] = {0};
    for (i = 0; i < n; i++)
        count[(int)letter(students[i].average)]++;
    printf("A=%d B=%d C=%d D=%d F=%d\n",
           count['A'], count['B'], count['C'], count['D'], count['F']);
    printf("marks of the first student: average %.2f\n",
           average(students[0].marks, MARKS));
}

int main(void)
{
    int n = read_students();
    sort_students(n);
    print_students(n);
    print_summary(n);
    return 0;
}
