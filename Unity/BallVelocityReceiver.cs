using UnityEngine;
using System.IO;
using System.Globalization;

public class BallVelocityReceiver : MonoBehaviour
{
    public Rigidbody rb;
    public float scaleFactor = 0.1f; // 속도 값 조절용
    public string filePath = "Assets/StreamingAssets/ball_speed.txt";

    void Start()
    {
        if (rb == null)
            rb = GetComponent<Rigidbody>();

        ApplySpeedFromFile();
    }

    public void ApplySpeedFromFile()
    {
        if (!File.Exists(filePath))
        {
            Debug.LogWarning("속도 파일이 존재하지 않습니다.");
            return;
        }

        string[] data = File.ReadAllText(filePath).Split(',');
        if (data.Length != 2) return;

        float speed = float.Parse(data[0], CultureInfo.InvariantCulture);
        float angle = float.Parse(data[1], CultureInfo.InvariantCulture);

        float rad = angle * Mathf.Deg2Rad;
        Vector3 direction = new Vector3(Mathf.Cos(rad), 0, Mathf.Sin(rad));

        rb.linearVelocity = direction * speed * scaleFactor;
    }
}
