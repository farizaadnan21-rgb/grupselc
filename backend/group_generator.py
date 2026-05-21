import random
import math
from backend.student import Student

class GroupGenerator:
    @staticmethod
    def chunk_list(lst, n):
        """Split a list into n chunks of roughly equal size."""
        k, m = divmod(len(lst), n)
        return [lst[i*k+min(i, m):(i+1)*k+min(i+1, m)] for i in range(n)]

    @classmethod
    def generate_groups(cls, students, method="balanced", num_groups=None, members_per_group=None):
        """
        Generate groups from a list of Student objects.
        
        Parameters:
        - students: List of Student objects.
        - method: "highest_grade", "random", "balanced".
        - num_groups: (int) Number of groups to create.
        - members_per_group: (int) Target number of members per group.
        
        Returns:
        - List of dicts, where each dict has:
          {
            "group_id": int,
            "group_name": str,
            "members": List of Student objects,
            "average_grade": float,
            "max_grade": float,
            "min_grade": float
          }
        """
        if not students:
            return []

        total_students = len(students)

        # Determine actual number of groups to create
        if num_groups is not None and num_groups > 0:
            k = min(num_groups, total_students)
        elif members_per_group is not None and members_per_group > 0:
            k = max(1, math.ceil(total_students / members_per_group))
            k = min(k, total_students)
        else:
            k = 1 # Fallback to 1 group

        # Initialize group list containers
        groups_members = [[] for _ in range(k)]

        if method == "random":
            # Shuffle students randomly and distribute
            shuffled_students = list(students)
            random.shuffle(shuffled_students)
            for idx, student in enumerate(shuffled_students):
                groups_members[idx % k].append(student)

        elif method == "highest_grade":
            # Sort students by grade descending (highest to lowest)
            sorted_students = sorted(students, key=lambda s: s.nilai, reverse=True)
            # Standard chunking: Top students go to early groups, lowest to later groups
            # To handle uneven sizes nicely, we split list into k chunks
            groups_members = cls.chunk_list(sorted_students, k)

        elif method == "balanced":
            # Balanced grouping using Serpentine/Zigzag sorting
            # Sort students by grade descending
            sorted_students = sorted(students, key=lambda s: s.nilai, reverse=True)
            
            # Serpentine distribution:
            # Row 0: Group 0, Group 1, Group 2... Group k-1
            # Row 1: Group k-1, Group k-2... Group 0
            # Row 2: Group 0, Group 1... Group k-1
            forward = True
            group_idx = 0
            for student in sorted_students:
                groups_members[group_idx].append(student)
                if forward:
                    if group_idx == k - 1:
                        forward = False
                    else:
                        group_idx += 1
                else:
                    if group_idx == 0:
                        forward = True
                    else:
                        group_idx -= 1

        else:
            raise ValueError(f"Unknown grouping method: {method}")

        # Construct final structured output with metadata and stats
        result_groups = []
        for i, members in enumerate(groups_members):
            if not members:
                continue
            
            grades = [m.nilai for m in members]
            avg_grade = sum(grades) / len(grades) if grades else 0.0
            max_g = max(grades) if grades else 0.0
            min_g = min(grades) if grades else 0.0

            result_groups.append({
                "group_id": i + 1,
                "group_name": f"Kelompok {i + 1}",
                "members": sorted(members, key=lambda s: s.nama), # Sort members inside the group alphabetically
                "average_grade": round(avg_grade, 2),
                "max_grade": round(max_g, 2),
                "min_grade": round(min_g, 2)
            })

        return result_groups
